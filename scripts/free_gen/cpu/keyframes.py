# Z-Image-Turbo on CPU: phase 1 encode prompts (Qwen3), free it, phase 2 denoise (bf16, AMX).
import sys, json, time, gc, torch, os
from transformers import AutoTokenizer, AutoModel
from diffusers import ZImagePipeline, ZImageTransformer2DModel, AutoencoderKL, FlowMatchEulerDiscreteScheduler
torch.set_num_threads(4)
M="/home/user/models/zimage"
jobs=[j for j in json.load(open(sys.argv[1])) if not os.path.exists(j["out"])]
tok=AutoTokenizer.from_pretrained(M,subfolder="tokenizer")
te=AutoModel.from_pretrained(M,subfolder="text_encoder",torch_dtype=torch.bfloat16).eval()
sch=FlowMatchEulerDiscreteScheduler.from_pretrained(M,subfolder="scheduler")
vae=AutoencoderKL.from_pretrained(M,subfolder="vae",torch_dtype=torch.float32)
pipe=ZImagePipeline(scheduler=sch,vae=vae,text_encoder=te,tokenizer=tok,transformer=None)
embs={}
with torch.no_grad():
    for j in jobs:
        pe,_=pipe.encode_prompt(prompt=j["prompt"],device="cpu",do_classifier_free_guidance=False)
        embs[j["id"]]=pe; print("enc",j["id"],flush=True)
pipe.text_encoder=None; del te; gc.collect()
pipe.transformer=ZImageTransformer2DModel.from_pretrained(M,subfolder="transformer",torch_dtype=torch.bfloat16).eval()
lats={}
for j in jobs:
    t0=time.time()
    with torch.no_grad():
        lats[j["id"]]=pipe(prompt_embeds=embs[j["id"]],height=j.get("h",1280),width=j.get("w",704),num_inference_steps=9,guidance_scale=0.0,
                generator=torch.Generator().manual_seed(j.get("seed",42)),output_type="latent").images
    torch.save(lats[j["id"]], j["out"]+".lat.pt")
    print("lat",j["id"],round(time.time()-t0),"s",flush=True)
pipe.transformer=None; gc.collect()
for j in jobs:
    with torch.no_grad():
        l=lats[j["id"]].to(torch.float32)
        l=l/pipe.vae.config.scaling_factor+pipe.vae.config.shift_factor
        img=pipe.vae.decode(l,return_dict=False)[0]
        im=pipe.image_processor.postprocess(img,output_type="pil")[0]
    im.save(j["out"]); print("img",j["id"],flush=True)
