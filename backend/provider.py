import os
import time
from pathlib import Path
from typing import Protocol
import psutil
from backend.prompts import messages

class RewriteProvider(Protocol):
    def rewrite(self, text: str, tone: str, strength: str) -> dict: ...

class LocalProvider:
    def __init__(self):
        self.path = Path(os.getenv('MODEL_PATH', 'models/qwen3-0.6b'))
        self.model = None
        self.tokenizer = None
        self.runtime_error = None
        try:
            import torch
        except (ImportError, OSError) as exc:
            self.runtime_error = 'PyTorch could not start. Check the local Python runtime installation.'
            if getattr(exc, 'winerror', None) == 4551:
                self.runtime_error = 'Windows Application Control blocked a PyTorch runtime library (WinError 4551).'

    def available(self):
        return self.runtime_error is None and (self.path / 'config.json').exists() and any(self.path.glob('*.safetensors'))

    def rewrite(self, text, tone, strength):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        start = time.perf_counter()
        if not self.available():
            raise FileNotFoundError('Download the model first using scripts/download_model.py.')
        if self.model is None:
            if psutil.virtual_memory().available < 2.5 * 1024**3:
                raise MemoryError('Close other apps to free at least 2.5 GiB of RAM before loading the model.')
            torch.set_num_threads(int(os.getenv('CPU_THREADS', '4')))
            self.tokenizer = AutoTokenizer.from_pretrained(self.path, local_files_only=True)
            self.model = AutoModelForCausalLM.from_pretrained(self.path, dtype=torch.bfloat16,
                local_files_only=True, attn_implementation='eager').eval()
        prompt = self.tokenizer.apply_chat_template(messages(text,tone,strength), tokenize=False,
            add_generation_prompt=True, enable_thinking=False)
        inputs = self.tokenizer(prompt, return_tensors='pt')
        if inputs.input_ids.shape[1] > 1024:
            raise ValueError('Draft is too complex for this local token limit. Shorten it and retry.')
        with torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=384, do_sample=False,
                max_time=float(os.getenv('INFERENCE_TIMEOUT','180')), pad_token_id=self.tokenizer.eos_token_id)
        generated = output[0, inputs.input_ids.shape[1]:]
        eos = self.model.generation_config.eos_token_id
        eos = [eos] if isinstance(eos,int) else eos
        if not len(generated) or generated[-1].item() not in eos:
            raise TimeoutError('Generation reached the time or output limit. Try a shorter draft.')
        result = self.tokenizer.decode(generated, skip_special_tokens=True).strip()
        if not result:
            raise ValueError('The model returned an empty rewrite. Please retry.')
        memory = psutil.Process().memory_info()
        return {'text':result, 'seconds':round(time.perf_counter()-start,2),
                'peak_process_mib':round(getattr(memory,'peak_wset',memory.rss)/1024**2,1),
                'model':'Qwen3-0.6B', 'precision':str(next(self.model.parameters()).dtype)}
