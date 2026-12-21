import os
# FastWan2.2-TI2V-5B (DMD, 3 steps) image-to-video on CPU (AMX bf16).
import sys, json, time, torch
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan, WanTransformer3DModel
from diffusers.utils import export_to_video, load_image
torch.set_num_threads(4)
M="/home/user/models/fastwan5b"
class DMD:
    order=1
    def __init__(s, steps=(1000,757,522), seed=0):
        s.steps=list(steps); s.g=torch.Generator().manual_seed(seed+7)
        class C: num_train_timesteps=1000
        s.config=C()
    def set_timesteps(s, n, device=None, **k):
        s.timesteps=torch.tensor(s.steps,dtype=torch.float32); s.i=0
    def step(s, v, t, x, return_dict=False, **k):
        sig=float(t)/1000.0
        x0=x.float()-sig*v.float()
        s.i+=1
        if s.i>=len(s.steps): return (x0.to(x.dtype),)
        sn=s.steps[s.i]/1000.0
        n=torch.randn(x0.shape,generator=s.g)
        return (((1-sn)*x0+sn*n).to(x.dtype),)
jobs=json.load(open(sys.argv[1]))
if os.environ.get("ONLY"): jobs=[j for j in jobs if j["id"] in os.environ["ONLY"].split(",")]
import os
vae=AutoencoderKLWan.from_pretrained(M,subfolder="vae",torch_dtype=torch.bfloat16 if os.environ.get("VAE_BF16") else torch.float32)
tr=WanTransformer3DModel.from_pretrained(M,subfolder="transformer",torch_dtype=torch.bfloat16)
pipe=WanImageToVideoPipeline(tokenizer=None,text_encoder=None,vae=vae,transformer=tr,transformer_2=None,scheduler=DMD(),
                             image_encoder=None,image_processor=None,boundary_ratio=None,expand_timesteps=True)
try:
    if not os.environ.get('NO_TILE'): pipe.vae.enable_tiling()
except Exception as e: print("no tiling",e)
for j in jobs:
    if os.path.exists(j['out']): continue
    t0=time.time()
    e=torch.load(j["emb"])
    pipe.scheduler=DMD(steps=j.get("steps",(1000,757,522)),seed=j.get("seed",0))
    img=load_image(j["image"]).convert("RGB").resize((j.get("w",704),j.get("h",1280)))
    with torch.no_grad():
        out=pipe(image=img,prompt_embeds=e["pos"],negative_prompt_embeds=e["neg"],height=j.get("h",1280),width=j.get("w",704),
                 num_frames=j.get("frames",49),guidance_scale=1.0,num_inference_steps=3,
                 generator=torch.Generator().manual_seed(j.get("seed",0))).frames[0]
    export_to_video(out,j["out"],fps=24)
    print("done",j["id"],round(time.time()-t0),"s",flush=True)
