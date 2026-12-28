from evaluate import run
from public_eval import evaluate
from desk import *
import torch,sys
from transformers import AutoModelForImageTextToText,AutoProcessor,BitsAndBytesConfig
path=sys.argv[1]
bits=int(sys.argv[2])
print('GPU',torch.cuda.get_device_name(),bits,flush=True)
processor=AutoProcessor.from_pretrained(path,trust_remote_code=True)
cfg=BitsAndBytesConfig(llm_int8_skip_modules=["vision_tower","adapter","lm_head"],load_in_4bit=bits==4,load_in_8bit=bits==8,bnb_4bit_compute_dtype=torch.float16,bnb_4bit_quant_type='nf4')
model=AutoModelForImageTextToText.from_pretrained(path,trust_remote_code=True,torch_dtype=torch.float16,quantization_config=cfg,device_map={'':0},attn_implementation='eager').eval()
def reader(im,prompt):
    messages=[dict(role='user',content=[dict(type='image'),dict(type='text',text=prompt)])]
    text=processor.tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    x=processor(text=text,images=[im.convert('RGB')],return_tensors='pt').to(model.device)
    for key,v in x.items():
        if torch.is_floating_point(v):x[key]=v.half()
    with torch.inference_mode():
        out=model.generate(**x,max_new_tokens=192 if prompt==prompts[2] else 105 if prompt==prompts[4] else 24,do_sample=False)
    ans=processor.post_process_image_text_to_text(out[:,x['input_ids'].shape[1]:])[0].strip()
    print('read',ans[:90].replace('\n',' '),flush=True)
    return ans
for task in sys.argv[3:]:
    if task=='cord':
        evaluate(reader,6)
        continue
    k=int(task)
    data=run(k,{2:12,3:15,4:30}[k],reader)
    data.update(gpu=torch.cuda.get_device_name(),bits=bits)
    Path(f'track{k}-{bits}.json').write_text(json.dumps(data,indent=2))
    print('RESULT',k,bits,data['metrics'],flush=True)

