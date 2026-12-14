"""Wortgrenzen per DTW: Zeile vs. Kette aus einzeln synthetisierten Wörtern (gleiche Stimme)."""
import json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
st = k.get_voice_style("am_onyx")*0.6 + k.get_voice_style("am_michael")*0.4
SR=24000
def trim(s, th=0.01):
    idx=np.where(np.abs(s)>th)[0]; return s[max(idx[0]-480,0):idx[-1]+480]
def feats(x):
    n=512; hop=240
    fr=np.stack([x[i:i+n]*np.hanning(n) for i in range(0,len(x)-n,hop)])
    S=np.abs(np.fft.rfft(fr,axis=1))**2
    f=np.fft.rfftfreq(n,1/SR); mel=lambda h:2595*np.log10(1+h/700)
    edges=np.linspace(mel(60),mel(8000),42); hz=700*(10**(edges/2595)-1)
    fb=np.stack([np.clip(np.minimum((f-hz[i])/(hz[i+1]-hz[i]),(hz[i+2]-f)/(hz[i+2]-hz[i+1])),0,None) for i in range(40)])
    M=np.log(S@fb.T+1e-8); M-=M.mean(0); return M/ (M.std(0)+1e-6)
def dtw(A,B):
    D=np.linalg.norm(A[:,None,:]-B[None,:,:],axis=2)
    N,Mm=D.shape; C=np.full((N+1,Mm+1),np.inf); C[0,0]=0
    for i in range(1,N+1):
        for j in range(1,Mm+1):
            C[i,j]=D[i-1,j-1]+min(C[i-1,j],C[i,j-1],C[i-1,j-1])
    i,j=N,Mm; path=[]
    while i>0 and j>0:
        path.append((i-1,j-1)); m=np.argmin([C[i-1,j-1],C[i-1,j],C[i,j-1]])
        if m==0:i,j=i-1,j-1
        elif m==1:i-=1
        else:j-=1
    return path[::-1]
meta=json.load(open('vo.json'))
for li,line in enumerate(meta):
    x,_=sf.read(f'vo_{li:02d}.wav')
    ws=line['text'].split()
    if len(ws)==1:
        line['words']=[{"w":ws[0],"s":0.0,"e":round(len(x)/SR,3)}]; continue
    parts=[]; bnd=[0]
    for w in ws:
        s,_=k.create(re.sub(r"[.,]","",w) or w,voice=st,speed=0.9,lang="en-us"); s=trim(s); parts.append(s); bnd.append(bnd[-1]+len(s))
    cat=np.concatenate(parts)
    A=feats(x); B=feats(cat); path=dtw(A,B)
    hop=240
    def map_b(sample):
        fb=sample/hop; cands=[i for i,j in path if j>=fb]; return (cands[0] if cands else len(A))*hop/SR
    starts=[0.0]+[round(map_b(b),3) for b in bnd[1:-1]]
    ends=starts[1:]+[round(len(x)/SR,3)]
    line['words']=[{"w":w,"s":a,"e":b} for w,a,b in zip(ws,starts,ends)]
    print(li, ' '.join(f"{w}@{a:.2f}" for w,a in zip(ws,starts)))
json.dump(meta,open('vo_aligned.json','w'),indent=1)
