"""Compact table: one line per usable figure, 2-16 limbs, form as an index; and the laws and features of the forms."""
import sys,time;sys.path.insert(0,'work');t0=time.time()
import numpy as np,pandas as pd,pickle
from base import usable
from core import forms
from trees import parse,moves
from form import canon
OUT='work/'
D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup].copy()
U['place']=U.source.astype(str)+'|'+U.site.astype(str)
KMAX=16
F={k:forms(k,True) for k in range(2,KMAX+1)};IX={k:{c:i for i,c in enumerate(F[k])} for k in F}
print('number of forms',{k:len(v) for k,v in F.items()},round(time.time()-t0,1))
U=U[U.k_t33.between(2,KMAX)].copy()
U['t']=[IX[k].get(c,-1) for k,c in zip(U.k_t33,U.cub_t33)];print('codes not found',(U.t<0).sum())
U['clear']=U['c1.0']==U.cub_t33;U['strict']=U['c1.5']==U.cub_t33
U['brand']=U.source.str.contains('brandberg',case=False)|U.site.astype(str).str.contains('brandberg',case=False)|U.region.astype(str).str.contains('brandberg',case=False)
U=U.rename(columns={'k_t33':'k'})[['id','k','t','clear','strict','mclass','technique','country','continent','region','source','site','place','half','brand','seen','family']].reset_index(drop=True)
U.to_parquet(OUT+'U.parquet')
# features and one-number law
def info(code):
    A=parse(code);lv={u for u in A if len(A[u])==1};c=sum(1 for u in A if len(A[u])==3 and sum(v in lv for v in A[u])==2)
    return c
def trans(k):
    """rows: forms with k limbs, columns: forms with k+1; S: stretches that make a new pair, O: the others"""
    a,b=F[k],IX[k+1];S=np.zeros((len(a),len(b)));O=np.zeros_like(S)
    for i,c in enumerate(a):
        A=parse(c);n=max(A)+1;lv={u for u in A if len(A[u])==1}
        for u in A:
            for v in A[u]:
                if u<v:
                    B={x:list(y) for x,y in A.items()};B[u][B[u].index(v)]=n;B[v][B[v].index(u)]=n;B[n]=[u,v,n+1];B[n+1]=[n];j=b[canon(B)]
                    new=False
                    if (u in lv)!=(v in lv):
                        x,y=(u,v) if u in lv else (v,u);new=sum(z in lv for z in A[y])==1
                    (S if new else O)[i,j]+=1
    return S,O
T={k:trans(k) for k in range(4,KMAX)}
print('transitions',round(time.time()-t0,1))
pickle.dump(dict(F=F,pairs={k:np.array([info(c) for c in F[k]]) for k in F},T=T),open(OUT+'qforms.pkl','wb'))
print({k:np.bincount([info(c) for c in F[k]]).tolist() for k in range(6,13)},round(time.time()-t0,1))
