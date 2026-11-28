"""Evaluate baseline and adapter in one GPU process with identical generation settings."""
import argparse
import json
import time
from pathlib import Path
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
from backend.prompts import messages
from backend.checks import protected_changes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--adapter', default='training/output/adapter')
    parser.add_argument('--output', default='training/output/comparison.json')
    args = parser.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit('A GPU is required for this evaluation script.')
    lock = json.loads(Path('model-lock.json').read_text())
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(lock['model'], revision=lock['revision'])
    base = AutoModelForCausalLM.from_pretrained(lock['model'], revision=lock['revision'], dtype=dtype).to('cuda').eval()
    model = PeftModel.from_pretrained(base, args.adapter).eval()
    rows = [json.loads(line) for line in Path('data/test.jsonl').read_text().splitlines()]
    results = []
    def generate(row):
        prompt = tokenizer.apply_chat_template(messages(row['text'],row['tone'],row['strength']),
            tokenize=False,add_generation_prompt=True,enable_thinking=False)
        inputs = tokenizer(prompt,return_tensors='pt').to('cuda')
        torch.cuda.synchronize()
        start = time.perf_counter()
        with torch.inference_mode():
            output = model.generate(**inputs,max_new_tokens=384,do_sample=False,pad_token_id=tokenizer.eos_token_id)
        torch.cuda.synchronize()
        tokens = output[0,inputs.input_ids.shape[1]:]
        text = tokenizer.decode(tokens,skip_special_tokens=True).strip()
        return {'text':text,'seconds':round(time.perf_counter()-start,3),
                'warnings':protected_changes(row['text'],text),'hit_output_limit':len(tokens)>=384}
    for row in rows:
        with model.disable_adapter():
            baseline = generate(row)
        custom = generate(row)
        results.append({'example_id':row['example_id'],'input':row['text'],'baseline':baseline,'clearline':custom,'human_review':None})
        print(row['example_id'], 'evaluated', flush=True)
    result = {'base':lock,'precision':str(dtype),'gpu':torch.cuda.get_device_name(0),
              'peak_gpu_bytes':torch.cuda.max_memory_allocated(),'results':results}
    Path(args.output).write_text(json.dumps(result,indent=2))
    print('Saved comparison. Human review is required before judging improvement.',flush=True)

if __name__ == '__main__':
    main()
