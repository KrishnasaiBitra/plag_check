# Model selection, 28 November 2026

Measured availability was 16,803,053,568 bytes total RAM, 5,063,299,072 bytes available RAM, and 303,898,517,504 bytes free disk. Other applications and Windows share RAM. Iris Xe is integrated graphics. The implementation uses CPU inference.

| Candidate | Original format | Weight download | Memory and CPU | Writing evidence |
| --- | --- | --- | --- | --- |
| Qwen3-0.6B | BF16 | Downloaded file measured at 1,503,300,328 bytes | Transformers CPU implemented. Runtime blocked before loading, so peak memory and speed unmeasured | Smallest trial candidate. Held-out evaluation attempted but blocked |
| Qwen3-1.7B | BF16 | Official repository lists 3.44 GB + 622 MB shards | CPU-compatible Transformers architecture. Overhead adds to roughly 4.06 GB weights, leaving little room under current free RAM | Larger candidate for later evaluation. Quality ranking unmeasured |
| SmolLM2-1.7B-Instruct | BF16 | Official safetensors file about 3.42 GB | Transformers CPU support. Runtime overhead and KV cache require measurement | English instruction model with documented rewriting tasks. Local quality unmeasured |

All three cards identify Apache-2.0 licensing. Retain applicable licences and notices when distributing weights. Dataset permissions remain separate. Official sources are [Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B), [Qwen3-1.7B files](https://huggingface.co/Qwen/Qwen3-1.7B/tree/main), and [SmolLM2-1.7B-Instruct](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct).

Qwen3-0.6B was selected provisionally for memory headroom. Downloaded tensor headers all report BF16. `model-lock.json` records the immutable revision. Weight size cannot predict actual process memory. Baseline selection and the 150-word limit need confirmation once generation runs.

Transformers supports direct loading of original safetensors through the Python provider interface. BF16 CPU compatibility and speed still require measurement on this installation. Windows Application Control blocked the PyTorch DLL before the planned memory test, including a normal-permission retry. The failure provides no evidence that model memory is insufficient.

An administrator or device owner needs to review the blocked runtime through the normal Application Control process, or provide an approved compatible PyTorch installation. Rerun the documented evaluation afterward.

Implementation references are [Transformers installation](https://huggingface.co/docs/transformers/main/installation), [Vite requirements](https://vite.dev/guide/), and [FastAPI documentation](https://fastapi.tiangolo.com/tutorial/).
