"""Collect a redacted receipt for the midterm browser and software checks."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree

import httpx
from ocs_qa.api import ModelClient
from ocs_qa.config import Settings
from ocs_qa.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'docs/progress_journal/evidence/week11'))
from verify_journal_basis import ReadOnlyStore

LOCAL = ROOT/'project/qa_system/runtime/midterm-20261211'
BROWSER = LOCAL/'browser'


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def main():
    suite = ElementTree.parse(LOCAL/'regression.xml')
    tests = suite.findall('.//testcase')
    assert len(tests) >= 114 and all(not list(t) for t in tests)
    offline = read(BROWSER/'receipt-offline.json')
    live_path = BROWSER/'receipt-live.json'
    if not live_path.exists():
        live_path = BROWSER/'receipt.json'  # Dated first collection, before adding the zero-overlap control.
    live = read(live_path)
    normal = [r for r in live['observations'] if r['label'] in ('normal','original PDF page')]
    assert len(normal) == 2 and all(r['passed'] for r in normal) and offline['passed']
    config = read(ROOT/'outputs/research/closing-experiment/freeze_manifest.json')['config']
    s = Settings(db_path=LOCAL/'demo.sqlite3',chat_key='local-transport-test',**config)
    store = ReadOnlyStore(s)
    def timeout(request):
        raise httpx.ReadTimeout('injected timeout',request=request)
    p = Pipeline(store, ModelClient(s,transport=httpx.MockTransport(timeout)))
    failed = p.answer('TB/T 2073-2020 零部件表面质量',generate=True)
    assert failed['status']=='api_error' and failed['error_code']=='timeout' and not failed['claims']
    billing = [json.loads(line) for line in (LOCAL/'api_usage.jsonl').read_text(encoding='utf8').splitlines() if line.strip()]
    receipt = {'checked_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
               'full_regression':{'passed':len(tests),'failures':0,'junit_seconds':float(suite.find('testsuite').get('time'))},
               'pipeline_sha256':sha256((ROOT/'project/qa_system/ocs_qa/pipeline.py').read_bytes()).hexdigest(),
               'live':{'time':live['captured_at'],'flows':normal},
               'browser_offline':offline,'exception_check':{'transport':'local httpx timeout injection','status':failed['status'],'error_code':failed['error_code']},
               'live_calls':len(billing),'reported_tokens':sum((e.get('usage') or {}).get('total_tokens',0) for e in billing),
               'offline_assets':{name:sha256((BROWSER/name).read_bytes()).hexdigest() for name in ('normal-screen.png','normal.png','clarification.png','resumed.png','missing.png','no-overlap.png','page.png')},
               'observed_limit':'A weather distractor with overlapping terms returned passages in retrieval-only mode. No generated answer was requested or graded for it.'}
    target=ROOT/'outputs/midterm-defense/validation/software.json'
    target.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print(json.dumps({k:receipt[k] for k in ('full_regression','exception_check','live_calls','reported_tokens')}))


if __name__ == '__main__':
    main()
