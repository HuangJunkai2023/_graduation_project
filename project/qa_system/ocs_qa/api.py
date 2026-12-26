"""DeepSeek generation and a separately configured embeddings endpoint."""
import json
import math
import time
import uuid
import re
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import httpx
from .protection import protected, writable, DEMO

_SCOPE = ContextVar("ocs_request_scope", default=None)


@contextmanager
def request_scope(run_id, question_id, configuration, attempt_id):
    """Bind only short identifiers. Never log question text, prompts, keys or evidence."""
    if any(not isinstance(s, str) or not re.fullmatch(r"[A-Za-z0-9_.+-]{1,96}", s)
           for s in [run_id, question_id, configuration]) or type(attempt_id) is not int or attempt_id < 1:
        raise ValueError("运行、题号、配置或尝试编号无效。")
    ids = []
    token = _SCOPE.set((dict(run_id=run_id, question_id=question_id,
                             configuration=configuration, attempt_id=attempt_id), ids))
    try:
        yield ids
    finally:
        _SCOPE.reset(token)


def token_usage(raw):
    """Restrict telemetry to counts from known fields, including cache information."""
    if not isinstance(raw, dict):
        return {}
    return {k: v for k, v in raw.items() if k in {"total_tokens", "prompt_tokens", "completion_tokens",
            "prompt_cache_hit_tokens", "prompt_cache_miss_tokens", "input_tokens", "output_tokens"}
            and type(v) is int and v >= 0}


class APIError(RuntimeError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


class ModelClient:
    def __init__(self, settings, transport=None, event_sink=None):
        self.settings = settings
        self.transport = transport
        base = DEMO.parent if protected(settings.db_path) else settings.db_path.parent
        self.event_sink = Path(event_sink) if event_sink else (base / 'api_usage.jsonl' if transport is None else None)
        if self.event_sink:
            writable(self.event_sink)
        self.last_request_metadata = None

    def _post(self, base, endpoint, key, payload, parse=None):
        started = time.perf_counter()
        event = {'request_id':uuid.uuid4().hex,'created_at':datetime.now(timezone.utc).isoformat(),
                 'host':urlsplit(base).hostname,'endpoint':endpoint,'requested_model':payload.get('model'),
                 'input_items':len(payload['input']) if isinstance(payload.get('input'),list) else None,
                 'http_status':None,'returned_model':None,'usage':{},'error_code':None}
        scope = _SCOPE.get()
        if scope:
            event.update(scope[0])
            scope[1].append(event["request_id"])
        if self.event_sink:
            writable(self.event_sink)
            self.event_sink.parent.mkdir(parents=True,exist_ok=True)
        try:
            if not key:
                raise APIError("missing_key", "未配置相应 API Key，请在本机 .env 中填写。")
            parts = urlsplit(base)
            if (not parts.hostname or parts.username or parts.password or parts.query or parts.fragment or
                    (parts.scheme != "https" and not (parts.scheme == "http" and
                     parts.hostname in ("localhost", "127.0.0.1") and parts.port))):
                raise APIError("invalid_endpoint", "API 地址须使用 HTTPS，本机测试地址除外。")
            with httpx.Client(timeout=self.settings.timeout, transport=self.transport, follow_redirects=False) as client:
                response = client.post(base.rstrip("/")+endpoint, headers={"Authorization": f"Bearer {key}"}, json=payload)
            event['http_status']=response.status_code
            if response.status_code != 200:
                code = response.status_code
                message = {401: "密钥无效或未授权", 402: "账户余额不足", 403: "接口无访问权限", 404: "模型或接口不存在", 429: "请求受到限流"}.get(code, "模型服务请求失败")
                # Never expose raw response bodies, URLs with credentials, or prompts.
                raise APIError(f"http_{code}", f"{message}（HTTP {code}）。")
            result = response.json()
            if not isinstance(result, dict): raise ValueError("not an object")
            model = result.get("model")
            if isinstance(model, str) and re.fullmatch(r"[A-Za-z0-9._/+:\-]{1,128}", model):
                event["returned_model"] = model
            event["usage"] = token_usage(result.get("usage"))
            return parse(result) if parse else result
        except APIError as exc:
            event['error_code']=exc.code
            raise
        except httpx.TimeoutException as exc:
            event['error_code']='timeout'
            raise APIError("timeout", "模型服务超时，请稍后重试。") from exc
        except httpx.RequestError as exc:
            event['error_code']='network'
            raise APIError("network", "无法连接模型服务，请检查网络和接口地址。") from exc
        except (ValueError, TypeError) as exc:
            event['error_code']='invalid_response'
            raise APIError("invalid_response", "模型服务返回了无效 JSON。") from exc
        finally:
            event['elapsed_ms']=round((time.perf_counter()-started)*1000,2)
            self.last_request_metadata=event
            if self.event_sink:
                with self.event_sink.open('a',encoding='utf-8') as handle:
                    handle.write(json.dumps(event,ensure_ascii=False)+'\n')

    def chat(self, system, prompt):
        return self._post(self.settings.chat_url, "/chat/completions", self.settings.chat_key, {
            "model": self.settings.chat_model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
            "thinking": {"type": "disabled"}, "temperature": 0, "max_tokens": 2400,
            "response_format": {"type": "json_object"}, "stream": False,
        }, self._parse_chat)

    @staticmethod
    def _parse_chat(data):
        try:
            choice = data["choices"][0]
            if choice.get("finish_reason") == "length": raise ValueError("truncated")
            content = choice["message"]["content"]
            if not isinstance(content, str) or not content.strip(): raise ValueError("empty")
            answer = json.loads(content)
            if not isinstance(answer, dict): raise ValueError("not object")
            return answer, token_usage(data.get("usage"))
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise APIError("invalid_response", "模型输出为空、截断或不符合 JSON 结构，未作为正常答案展示。") from exc

    def embed(self, texts):
        if not self.settings.embedding_url or not self.settings.embedding_model:
            raise APIError("embedding_not_configured", "尚未配置独立的 Embedding 服务；可先使用 BM25。")
        if not texts: return []
        return self._post(self.settings.embedding_url, "/embeddings", self.settings.embedding_key,
                          {"model": self.settings.embedding_model, "input": texts},
                          lambda data: self._parse_vectors(data, len(texts)))

    @staticmethod
    def _parse_vectors(data, count):
        try:
            items = sorted(data["data"], key=lambda x: x["index"])
            if any(type(x["index"]) is not int for x in items) or [x["index"] for x in items] != list(range(count)):
                raise ValueError("indices")
            vectors = [x["embedding"] for x in items]
            dimensions = {len(v) for v in vectors}
            if len(dimensions) != 1 or not next(iter(dimensions)): raise ValueError("dimensions")
            for vector in vectors:
                if any(type(v) not in (int, float) or not math.isfinite(v) for v in vector) or sum(v*v for v in vector) == 0:
                    raise ValueError("invalid vector")
            return vectors
        except (KeyError, TypeError, ValueError) as exc:
            raise APIError("invalid_embedding", "向量服务返回数量、顺序或维度异常。") from exc
