"""How much hangs on the joints in doubt? Leave them open (code c1.0) and settle them by lot, every way of joining the arms at a crossing alike, twenty times over. The eight forms with six to eight limbs."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np
from base import *;from weight import *
from form import canon
from scipy.stats import chi2
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,8)].copy();E['k']=E.k_t33.astype(int);m=E.mclass.str.replace(' ?','',regex=False)
def settle(c,rng):
    A={u:list(v) for u,v in parse(c).items()};n=max(A)+1
    for u in list(A):
        if len(A[u])>3:
            arms=A[u][:];rng.shuffle(arms);new=[u]                                   # u keeps the first three; every other arm goes on a stretch picked by lot
            for z in arms: A[z][A[z].index(u)]=None
            loc=[(u,a) for a in arms[:3]];adj={u:arms[:3]}
            for a in arms[3:]:
                x,y=loc[int(rng.integers(len(loc)))];w=n;n+=1;loc.remove((x,y));loc+=[(x,w),(w,y),(w,a)]
            B={}
            for x,y in loc: B.setdefault(x,[]).append(y);B.setdefault(y,[]).append(x)
            for x in B:
                if x in arms: A[x][A[x].index(None)]=B[x][0]
                else: A[x]=B[x]
    return canon(A)
def eight(F,ks=(6,7,8)):
    f=[];c=[];x=0;df=0
    for k in ks: n=F[k];e=n.sum()*np.asarray(LAW[k]);o=np.argsort(-e);f+=n[o].tolist();c+=e[o].tolist();x+=((n-e)**2/e).sum();df+=len(e)-1
    return np.array(f),np.array(c),x,df
out={}
for name,mask in (('people',m.isin(['anthropomorph','hunter_warrior'])),('goats',m=='caprid'),('ships',m=='bronze_age_ship'),('paintings',E.technique=='painting')):
    q=E[mask];R=[];op=[(k,c,r) for k,c,r in zip(q.k,q['c1.0'],q.cub_t33)];dou=sum(c!=r for k,c,r in op)
    for s in range(20):
        rng=np.random.default_rng(s);F={k:np.zeros(len(CODE[k])) for k in (6,7,8)}
        for k,c,r in op:
            z=c if c==r else settle(c,rng)
            if z in IX[k]: F[k][IX[k][z]]+=1
        R.append(eight(F))
    f=np.array([r[0] for r in R]);x=np.array([r[2] for r in R]);print(name,len(q),'in doubt',dou,'limbs lost',len(q)-int(f[0].sum()));print('  by lot, mean ',np.round(f.mean(0)).astype(int).tolist());print('  least, most  ',f.min(0).astype(int).tolist(),f.max(0).astype(int).tolist());print('  the count    ',np.round(R[0][1]).astype(int).tolist(),'chi2',np.round(np.percentile(x,[0,50,100]),1).tolist(),'df',R[0][3],'p',np.round(chi2.sf(np.percentile(x,[0,50,100]),R[0][3]),3).tolist());out[name]=dict(mean=np.round(f.mean(0),1).tolist(),count=np.round(R[0][1],1).tolist(),chi2=np.percentile(x,[0,50,100]).tolist())
json.dump(out,open('g11/facts5.json','w'),indent=1)
