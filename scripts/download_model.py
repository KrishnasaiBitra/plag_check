"""Download public original weights, record immutable revision, never use a token."""
import json
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download

model = 'Qwen/Qwen3-0.6B'
lock_path = Path('model-lock.json')
revision = json.loads(lock_path.read_text())['revision'] if lock_path.exists() else None
info = HfApi().model_info(model, revision=revision, token=False)
destination = Path('models/qwen3-0.6b')
snapshot_download(model, revision=info.sha, local_dir=destination, token=False,
    allow_patterns=['*.json','*.safetensors','*.txt','*.jinja','LICENSE*','README.md'])
manifest = {'model':model, 'revision':info.sha, 'precision':'bfloat16', 'quantized':False}
destination.joinpath('revision.json').write_text(json.dumps(manifest,indent=2))
Path('model-lock.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest))
