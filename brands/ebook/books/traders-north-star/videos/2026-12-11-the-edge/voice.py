import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
st = k.get_voice_style("am_onyx")*0.6 + k.get_voice_style("am_michael")*0.4
SP=0.9
L = ["The entry was perfect.","The trade still failed.","Again.","One more trade.","Revenge.","Tilt.",
"The market didn't break you.","Trading without rules did.","Rules before entries.","Patience over impulse.",
"Calm is a position too.","The edge was never the entry.","It's the mind behind it.",
"The Trader's North Star.","Comment trading,","to get access to the trading mentality."]
def trim(s, sr, th=0.01):
    idx=np.where(np.abs(s)>th)[0]
    a=max(idx[0]-int(0.02*sr),0); b=min(idx[-1]+int(0.06*sr),len(s))
    return s[a:b]
res=[]
for i,t in enumerate(L):
    s,sr=k.create(t,voice=st,speed=SP,lang="en-us"); s=trim(s,sr); sf.write(f"vo_{i:02d}.wav",s,sr)
    D=len(s)/sr; words=t.split()
    ends=[]
    for j in range(1,len(words)):
        p=" ".join(words[:j]); p=re.sub(r"[.,]$","",p)
        q,_=k.create(p,voice=st,speed=SP,lang="en-us"); q=trim(q,sr); ends.append(len(q)/sr)
    ends.append(D)
    # prefixes carry final lengthening: scale so monotonic and within D
    ends=[min(e*0.93,D) if j<len(words)-1 else D for j,e in enumerate(ends)]
    starts=[0.0]+ends[:-1]
    res.append({"text":t,"dur":round(D,3),"words":[{"w":w,"s":round(a,3),"e":round(b,3)} for w,a,b in zip(words,starts,ends)]})
    print(i, t, round(D,2))
json.dump(res,open("vo.json","w"),indent=1)
