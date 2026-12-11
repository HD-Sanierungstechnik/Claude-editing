# Monte-Carlo-Simulationen für Kapitel 2 (Verlustserien, Risiko pro Trade). Ausführen: python3 simulation_kapitel2.py
import random
random.seed(7)
def streak_prob(n,k,p=0.5,N=100000):
    c=0
    for _ in range(N):
        s=m=0
        for i in range(n):
            if random.random()<p: s+=1; m=max(m,s)
            else: s=0
        if m>=k: c+=1
    return c/N
for k in (5,6,7,8,10):
    print('50%loss n=100 streak>=',k, streak_prob(100,k))
for k in (6,8,10):
    print('60%loss n=100 streak>=',k, streak_prob(100,k,0.6))
def ruin(risk,N=20000,n=200,w=0.4,R=2):
    dd50=0; fin=[]
    for _ in range(N):
        e=1.0;peak=1.0;hit=False
        for i in range(n):
            e*= (1+risk*R) if random.random()<w else (1-risk)
            if e<=0.5: hit=True
        if hit: dd50+=1
        fin.append(e)
    fin.sort()
    return dd50/N, fin[N//2], sum(1 for f in fin if f<1)/N
for r in (0.01,0.02,0.05,0.10,0.20):
    print(r, ruin(r))
