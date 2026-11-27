# Optional LoRA experiment

The baseline is original BF16 Qwen3-0.6B on CPU. Training is optional. The laptop's integrated graphics cannot run this CUDA workflow. No training job has been executed.

Use a separate NVIDIA GPU environment with native BF16 support and at least 8 GiB VRAM for an initial trial. This is a conservative admission threshold, not a measured guarantee. The base weights occupy about 1.5 GB, while activations, gradients, optimizer state, and runtime allocations add memory. Run a short pilot and inspect recorded peak allocation before a longer run. Free notebook access and uninterrupted runtime are uncertain.

Install the application's requirements in a compatible Python environment, then install `peft` and `accelerate`. The Windows inference runtime is currently blocked by Application Control. Use the GPU host's official PyTorch CUDA installation instructions. Record `pip freeze` in that environment. PEFT/CUDA package compatibility and training throughput remain untested.

```powershell
python -m training.train_lora --train data/train.jsonl --validation data/validation.jsonl
```

The script uses original BF16 weights, LoRA rank 8 on q/v projections, sequence limit 512, batch size 1, gradient accumulation 8, two epochs, and gradient checkpointing. It rejects oversized examples rather than truncating labels. Only assistant tokens contribute to loss. The model revision comes from `model-lock.json`. The run file records data hashes, training settings, GPU, and base revision. Save checkpoints and the run metadata outside ephemeral notebook storage.

Resume a saved epoch checkpoint with `--resume training/output/checkpoint-N`. Adapter weights and tokenizer are saved under `training/output/adapter`. Resume behavior is implemented but untested. Dataset document grouping still needs human review beyond the script's ID and identical-input overlap checks.

To evaluate an adapter, load it onto the same revision using `PeftModel.from_pretrained`, keep the same prompt and generation settings, and run the held-out passages. The current application serves the baseline. Adapter integration should follow an improvement demonstrated in human review.

The base uses Apache-2.0. Preserve model licence and notices when distributing weights or adapters and check the licences of every additional dataset. The original model download includes its available licence files.

References are [PEFT LoRA](https://huggingface.co/docs/peft/main/package_reference/lora) and the [model card](https://huggingface.co/Qwen/Qwen3-0.6B).

