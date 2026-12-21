# Encode prompts with UMT5 (bf16) once, save embeds; keeps RAM free for the transformer.
import sys, json, torch
from transformers import UMT5EncoderModel, AutoTokenizer
M="/home/user/models/fastwan5b"
tok=AutoTokenizer.from_pretrained(M,subfolder="tokenizer")
te=UMT5EncoderModel.from_pretrained(M,subfolder="text_encoder",torch_dtype=torch.bfloat16).eval()
jobs=json.load(open(sys.argv[1]))
NEG=("cartoon, chibi, toy, plastic, clay, deformed face, distorted eyes, extra fingers, text, letters, subtitles, watermark, static, still picture, "
     "flicker, overexposed, low quality, worst quality, blurry face, morphing, ugly, disfigured")
def enc(t):
    x=tok([t],padding="max_length",max_length=512,truncation=True,add_special_tokens=True,return_attention_mask=True,return_tensors="pt")
    with torch.no_grad():
        h=te(x.input_ids,x.attention_mask).last_hidden_state
    n=int(x.attention_mask.sum())
    h=h[:, :n]; h=torch.cat([h, h.new_zeros(1,512-n,h.shape[-1])],1)
    return h
for j in jobs:
    torch.save({"pos":enc(j["prompt"]),"neg":enc(NEG)}, j["emb"])
    print("enc",j["id"],flush=True)
