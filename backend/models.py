"""Describe only model artifacts that actually exist on this server."""
import json
import os
from pathlib import Path

BASE_ID = "qwen3-baseline"
CUSTOM_ID = "clearline-v1"


def adapter_path():
    return Path(os.getenv("ADAPTER_PATH", "models/clearline-v1"))


def adapter_status():
    path = adapter_path()
    required = ["adapter_config.json", "adapter_model.safetensors", "clearline-model.json"]
    if not all((path / name).is_file() for name in required):
        return False, "Training weights have not been installed."
    try:
        manifest = json.loads((path / "clearline-model.json").read_text())
        lock = json.loads(Path("model-lock.json").read_text())
        config = json.loads((path / "adapter_config.json").read_text())
        if manifest["base"] != lock or config["base_model_name_or_path"] != lock["model"]:
            return False, "Adapter and base-model revisions do not match."
    except (OSError, ValueError, KeyError):
        return False, "The custom model metadata is invalid."
    return True, None


def catalog(provider):
    installed, reason = adapter_status()
    ready = provider.available()
    base_reason = provider.runtime_error or "Download the base model to enable inference."
    return [
        {"id": BASE_ID, "name": "Qwen3 baseline", "kind": "Open-weight base model",
         "description": "The original model with Clearline's editing instructions.",
         "available": ready, "reason": None if ready else base_reason},
        {"id": CUSTOM_ID, "name": "Clearline v1", "kind": "Custom LoRA model · experimental",
         "description": "A trainable writing model adapted to reviewed before-and-after examples.",
         "available": ready and installed, "reason": reason or (None if ready else base_reason)},
    ]
