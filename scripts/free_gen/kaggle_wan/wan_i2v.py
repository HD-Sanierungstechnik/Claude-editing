# Runs on a free Kaggle GPU (T4 16 GB): animates approved keyframes with Wan 2.2 TI2V-5B.
# Input: dataset "tns-keyframes" with shots.json [{"id": "s03", "image": "s03.png", "prompt": "...", "frames": 73}]
# Output: /kaggle/working/<id>.mp4 (24 fps), downloaded with `kaggle kernels output`.
# Status: written 14.12.2026, not yet run (needs the user's free Kaggle token).
import json, subprocess, sys, glob, os
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "ftfy", "imageio-ffmpeg"], check=True)
import numpy as np, torch
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video, load_image

src = glob.glob("/kaggle/input/*/shots.json")[0]
root = os.path.dirname(src)
shots = json.load(open(src))
mid = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(mid, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(mid, vae=vae, torch_dtype=torch.float16)  # T4 has no bf16
pipe.enable_model_cpu_offload()
pipe.vae.enable_tiling()
NEG = ("cartoon, chibi, toy, plastic, clay, deformed face, extra fingers, text, letters, watermark, "
       "static, frozen, flicker, low quality, blurry face, morphing")
for s in shots:
    out = f"/kaggle/working/{s['id']}.mp4"
    if os.path.exists(out):
        continue
    img = load_image(os.path.join(root, s["image"]))
    h, w = 1280, 704  # 9:16, multiple of 32
    img = img.resize((w, h))
    frames = pipe(image=img, prompt=s["prompt"], negative_prompt=NEG, height=h, width=w,
                  num_frames=s.get("frames", 73), guidance_scale=5.0, num_inference_steps=s.get("steps", 40),
                  generator=torch.Generator("cpu").manual_seed(s.get("seed", 42))).frames[0]
    export_to_video(frames, out, fps=24)
    print("done", s["id"], flush=True)
