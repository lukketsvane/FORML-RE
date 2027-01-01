"""What if every point of a line had the same chance of the next limb, and not every stretch? Figures are grown from a line of length one, with limbs as long as that, of any length up to that, or a third as long; and the shares of their forms are held against the count. And do opposite habits cancel? Half the makers favour the body four to one, half the limbs four to one."""
import sys,json;sys.path.insert(0,'work')
import numpy as np
from core import forms,index,law
from form import canon
N=20000;KS=(6,8,10,12);rng=np.random.default_rng(11);IX={k:index(k,True) for k in KS};P={k:np.asarray(law(k,cubic=True),float) for k in KS}
def grow(limb):
    A={0:[1],1:[0]};S=[(0,1,1.)];n=2;o={}
    for k in range(3,13):
        w=np.array([s[2] for s in S]);u,v,l=S.pop(rng.choice(len(S),p=w/w.sum()));x=rng.random()*l;A[u].remove(v);A[v].remove(u);A[u].append(n);A[v].append(n);A[n]=[u,v,n+1];A[n+1]=[n];S+=[(u,n,x),(n,v,l-x),(n,n+1,limb())];n+=2
        if k in KS: o[k]=IX[k][canon(A)]
    return o
R={}
for name,limb in (('as long as the first line',lambda:1.),('of any length up to that',lambda:rng.random()),('a third as long',lambda:1/3)):
    T={k:np.zeros(len(P[k])) for k in KS}
    for _ in range(N):
        for k,i in grow(limb).items(): T[k][i]+=1
    R[name]={k:50*float(abs(T[k]/N-P[k]).sum()) for k in KS};print('limbs',name,'| of 100 figures, so many would have to change form:',' '.join(f'{k}: {v:.1f}' for k,v in R[name].items()))
R['luck']={k:float(np.mean([50*abs(rng.multinomial(N,P[k])/N-P[k]).sum() for _ in range(100)])) for k in KS};print('luck',R['luck'])
from alpha import grow as weigh
A,B=weigh(.2,12),weigh(.8,12);R['habits']={}
for k in KS: i=int(np.argmax(weigh(1-1e-9,12)[k]));m=(A[k]+B[k])/2;R['habits'][k]=dict(one_line=float(m[i]),count=float(P[k][i]),off=50*float(abs(m-P[k]).sum()));print(k,'limbs, opposite habits: on one line %.1f of 100, the count %.1f, off the count %.1f'%(100*m[i],100*P[k][i],R['habits'][k]['off']))
json.dump(R,open('work/points.json','w'),indent=1)
