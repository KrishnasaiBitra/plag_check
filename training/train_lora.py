"""Optional NVIDIA GPU workflow. Run as python -m training.train_lora --help."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer,Trainer,TrainingArguments,DataCollatorForSeq2Seq
from peft import LoraConfig,get_peft_model
from backend.prompts import messages

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--train',required=True)
    parser.add_argument('--validation',required=True)
    parser.add_argument('--output',default='training/output')
    parser.add_argument('--resume',default=None)
    parser.add_argument('--precision',choices=['auto','bf16','fp16'],default='auto')
    args=parser.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit('This workflow needs an NVIDIA GPU. No training was started.')
    if torch.cuda.get_device_properties(0).total_memory < 8*1024**3:
        raise SystemExit('Use a GPU with at least 8 GiB for this conservative pilot. Actual peak must be measured.')
    precision = args.precision
    if precision == 'auto':
        precision = 'bf16' if torch.cuda.is_bf16_supported() else 'fp16'
    if precision == 'bf16' and not torch.cuda.is_bf16_supported():
        raise SystemExit('This GPU does not support BF16. Use --precision fp16.')
    dtype = torch.bfloat16 if precision == 'bf16' else torch.float16
    print(f'Training precision: {precision}. Base weights remain unquantized.', flush=True)
    lock=json.loads(Path('model-lock.json').read_text())
    tokenizer=AutoTokenizer.from_pretrained(lock['model'],revision=lock['revision'])
    tokenizer.pad_token=tokenizer.eos_token
    model=AutoModelForCausalLM.from_pretrained(lock['model'],revision=lock['revision'],dtype=dtype)
    model=get_peft_model(model,LoraConfig(r=8,lora_alpha=16,lora_dropout=0.05,target_modules=['q_proj','v_proj'],task_type='CAUSAL_LM'))
    model.config.use_cache=False
    def read(path):
        rows=[json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines()]
        encoded=[]
        for row in rows:
            if not row['source_or_permission']:
                raise ValueError('Permission information is required.')
            chat=messages(row['input'],row['tone'],row['rewrite_strength'])
            prompt=tokenizer.apply_chat_template(chat,tokenize=False,add_generation_prompt=True,enable_thinking=False)
            prefix=tokenizer(prompt,add_special_tokens=False)['input_ids']
            answer=tokenizer(row['output'],add_special_tokens=False)['input_ids']+[tokenizer.eos_token_id]
            ids=prefix+answer
            if len(ids)>512:
                raise ValueError(f"Example {row['example_id']} exceeds 512 tokens. Shorten it explicitly.")
            encoded.append({'input_ids':ids,'attention_mask':[1]*len(ids),'labels':[-100]*len(prefix)+answer})
        return rows,encoded
    train_rows,train=read(args.train)
    validation_rows,validation=read(args.validation)
    if {r['example_id'] for r in train_rows}&{r['example_id'] for r in validation_rows}:
        raise ValueError('Training and validation IDs overlap.')
    if {r['input'].strip() for r in train_rows}&{r['input'].strip() for r in validation_rows}:
        raise ValueError('Training and validation inputs overlap.')
    settings=TrainingArguments(output_dir=args.output,per_device_train_batch_size=1,per_device_eval_batch_size=1,
        gradient_accumulation_steps=8,gradient_checkpointing=True,gradient_checkpointing_kwargs={'use_reentrant':False},
        num_train_epochs=3,learning_rate=1e-4,bf16=precision=='bf16',fp16=precision=='fp16',eval_strategy='epoch',save_strategy='epoch',
        save_total_limit=2,logging_steps=1,report_to='none',seed=42,load_best_model_at_end=True)
    Path(args.output).mkdir(parents=True,exist_ok=True)
    metadata={'base':lock,'dataset_sha256':{p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in [args.train,args.validation]},
              'settings':settings.to_dict(),'adapter':'r8 q_proj v_proj','gpu':torch.cuda.get_device_name(0),'precision':precision}
    Path(args.output,'run.json').write_text(json.dumps(metadata,indent=2,default=str))
    trainer=Trainer(model=model,args=settings,train_dataset=train,eval_dataset=validation,
        data_collator=DataCollatorForSeq2Seq(tokenizer,padding=True,label_pad_token_id=-100))
    trainer.train(resume_from_checkpoint=args.resume)
    trainer.save_model(args.output+'/adapter')
    tokenizer.save_pretrained(args.output+'/adapter')
    manifest = {'name':'Clearline v1','base':lock,'precision':precision,'experimental':True,
                'train_examples':len(train),'validation_examples':len(validation),'dataset_sha256':metadata['dataset_sha256']}
    Path(args.output,'adapter','clearline-model.json').write_text(json.dumps(manifest,indent=2))
    Path(args.output,'environment.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
    Path(args.output,'peak-memory.json').write_text(json.dumps({'gpu_peak_bytes':torch.cuda.max_memory_allocated()}))

if __name__=='__main__':
    main()
