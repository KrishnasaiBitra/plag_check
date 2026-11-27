# Clearline

A local English writing workspace built with React, TypeScript, Vite, FastAPI, and original BF16 Qwen3-0.6B weights. Tone and rewrite strength, side-by-side comparison, word highlighting, copy/download, and an installable PWA shell are included.

## Start on this laptop

Open PowerShell in this project folder and run

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

Open http://127.0.0.1:8000. Keep the terminal running. The first rewrite loads the model and takes longer. Use one server worker to keep a single model and inference queue.

## Set up a fresh Windows checkout

Node 22.12+ or the tested Node 24.18, and Python 3.14 were used. Dependency versions are recorded in `package-lock.json` and `requirements.txt`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd ci
.\.venv\Scripts\python.exe scripts/download_model.py
npm.cmd run build
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

The download is about 1.5 GB and needs internet once. Model files live in the ignored `models/qwen3-0.6b` folder. `model-lock.json` records the downloaded immutable revision. For a reproducible re-download, the downloader uses the existing lock. No account or API key is required.

Optional settings are in `.env.example`. Copy it to `.env` only if you want to change defaults. The inference provider uses CPU and BF16 directly. There is no automatic precision conversion or quantization. The i7 integrated graphics is not used as a CUDA device.

For development, start the backend and run `npm.cmd run dev` in a second terminal. Vite forwards `/api` to localhost port 8000. The production build serves the website and API from one localhost origin. API documentation is available at `/docs` for future clients.

## Privacy and installation

Drafts are held in memory and disappear when the page reloads. There is no draft history, database, analytics, or default text logging. Copy and download are explicit user actions. The model and application assets are stored locally. The service worker caches application assets, including local fonts. API responses are marked no-store and excluded from offline navigation fallback.

Use the browser's install action or the app's Install app button when the browser offers it. PWA installation needs a supported browser and localhost or HTTPS. The installed shell requires the local Python backend for AI rewriting. Mobile access needs a separately designed hosting setup.

## Checks and evaluation

```powershell
npm.cmd run build
.\.venv\Scripts\python.exe -m scripts.test_api
.\.venv\Scripts\python.exe -m scripts.evaluate
```

The evaluator saves held-out passages and outputs to `evaluation/baseline.json`. It measures end-to-end generation time and Windows process peak working set, including model loading on the first call. Peak working set is process-wide and cumulative, and differs from model weight size and GPU VRAM. See `docs/EVALUATION.md` for measured findings and verification limits.

The starting limit is 150 words, 4,000 characters, 1,024 prompt tokens and 384 generated tokens. Generation has a 180-second soft limit and a 240-second API wait limit. A running CPU operation can finish after a timeout. The single-job gate remains occupied until it actually completes. The interface displays errors for unavailable inference, invalid input, busy inference, and timeout.

Review all rewrites. Deterministic checks flag differences in numbers, URL strings, double-quoted text, and bracketed citations. They cannot establish semantic equivalence, verify all names/units/dates, or guarantee compliance with embedded-instruction handling.

## Training and data

See `docs/DATASET.md` for the JSONL format and a 100–200-pair pilot plan, and `docs/TRAINING.md` for the optional BF16 LoRA script. Demonstration records are provided. A reviewed production dataset and GPU training results require further work.

## Model choice

See `docs/MODELS.md` for the candidate comparison and official documentation. This is a small-model baseline whose writing quality requires human review.

# plag_check
