# Verification record

## Implemented and tested

- Production TypeScript and Vite build passed and generated the PWA manifest and service worker.
- Six automated checks passed for unavailable inference, oversized input, blank input, invalid tone, disallowed origins, and protected-detail checks.
- Model download completed. Safetensors headers report BF16 for every tensor. The file is 1,503,300,328 bytes. The revision is in `model-lock.json`.
- Windows reported 4.7 GiB free RAM and about 283 GiB free disk at inspection.

## Implemented but unverified end to end

- React editor, tone and strength controls, word count, word diff, clipboard, text download, responsive styles, and installable PWA configuration.
- CPU generation, single-job gate, generation timeout, model-load memory guard, and output-limit handling.
- BF16 LoRA script with checkpoint resume, dataset hashes, base revision, assistant-only loss, and GPU memory recording.

## Blockers and remaining work

PyTorch 2.15.0 under Python 3.14 failed to import with Windows error 4551, Application Control blocking `torch_python.dll` or a dependency. Retrying with normal execution permissions produced the same error. All six held-out requests returned HTTP 503. `evaluation/baseline.json` records failures. Writing quality, inference latency and runtime memory remain unmeasured.

Uvicorn reported startup on localhost, but connections to ports 8000 and 8010 timed out, including a normal-permission connection retry. The in-app browser also timed out. Visual inspection, mobile interaction, clipboard/download interaction, PWA installation, offline behavior, and the full actual-model flow remain unverified. In-process API checks do not establish that Windows permits localhost access.

The 150-word limit, 384-token output cap, four CPU threads, and timeout values are provisional. Measure short and maximum-size drafts after runtime and localhost access work. Review factual consistency, meaning, grammar, readability, tone and unnecessary edits with human reviewers.

`npm audit` reported four moderate findings in development dependencies through Workbox, glob and minimatch. A compatible `npm audit fix` attempt left these unresolved. Review compatible PWA build dependency updates before release.

Three demonstration pairs exist. The reviewed 100–200-pair pilot, document-level splits, GPU package validation, training, and baseline-versus-adapter comparison require further work. See the dataset and training guides.
