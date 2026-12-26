import httpx
import pytest
from ocs_qa.api import ModelClient, APIError, request_scope
from ocs_qa.config import Settings
from ocs_qa.study import load_questions


def make_client(tmp_path, handler):
    s = Settings(db_path=tmp_path / "trial.db", chat_key="secret-test", embedding_key="hidden",
                 embedding_url="https://embed.example", embedding_model="test-embed")
    return ModelClient(s, httpx.MockTransport(handler), event_sink=tmp_path / "usage.jsonl")


def test_masked_scope_handles_multiple_calls_and_resets(tmp_path):
    def handler(req):
        if req.url.path.endswith("embeddings"):
            return httpx.Response(200, json={"model":"test-embed", "data":[{"index":0, "embedding":[1,2]}]})
        return httpx.Response(200, json={"model":"server-v2", "usage":{"total_tokens":7, "dump":"private"},
               "choices":[{"message":{"content":'{"status":"insufficient"}'}}]})
    client = make_client(tmp_path, handler)
    with request_scope("trial", "test-002", "B3", 2) as ids:
        client.embed(["private input"])
        client.chat("private system", "private question")
    client.chat("outside", "outside")
    events = load_questions(client.event_sink)
    assert [e["request_id"] for e in events[:2]] == ids and len(set(ids)) == 2
    assert not any(secret in str(events) for secret in ["secret-test", "hidden", "private", "outside"])
    assert "run_id" not in events[2] and events[1]["returned_model"] == "server-v2"
    assert all(e["configuration"] == "B3" and e["attempt_id"] == 2 and e["question_id"] == "test-002"
               for e in events[:2])


@pytest.mark.parametrize("status,kind,error", [
    (200,"chat","invalid_response"), (200,"embed","invalid_embedding"), (401,"chat","http_401")])
def test_invalid_payload_logged_as_failure(tmp_path,status,kind,error):
    client = make_client(tmp_path, lambda r: httpx.Response(status,json={"data":[],"choices":[]}))
    with pytest.raises(APIError), request_scope("trial", "test-001", "A2", 1) as ids:
        client.chat("s","q") if kind == "chat" else client.embed(["q"])
    assert client.last_request_metadata["error_code"] == error
    assert load_questions(client.event_sink)[0]["request_id"] == ids[0]


def test_log_identifiers_cannot_contain_raw_question():
    with pytest.raises(ValueError), request_scope("run", "what is the standard?", "A2", 1):
        pytest.fail()
