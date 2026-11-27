"""Run only permission-cleared held-out examples. Explicitly saves evaluation outputs."""
import argparse
import json
from pathlib import Path
from fastapi.testclient import TestClient
from backend.app import app

parser = argparse.ArgumentParser()
parser.add_argument('--input',default='data/test.jsonl')
parser.add_argument('--output',default='evaluation/baseline.json')
args = parser.parse_args()
results = []
with TestClient(app) as client:
    for line in Path(args.input).read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        response = client.post('/api/rewrite',json={k:row[k] for k in ['text','tone','strength']})
        result = {'example_id':row['example_id'], 'input':row['text'], 'status':response.status_code,
                  'result':response.json(), 'human_review':None}
        results.append(result)
        Path(args.output).parent.mkdir(parents=True,exist_ok=True)
        Path(args.output).write_text(json.dumps({'model':json.loads(Path('model-lock.json').read_text()),'results':results},indent=2),encoding='utf-8')
        print(row['example_id'],response.status_code,flush=True)
