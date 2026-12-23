import sys;sys.path.insert(0,'work')
import pandas as pd,numpy as np,pickle,json
from mlib import *
from collections import Counter
E=pd.read_pickle('work/E.pkl');T={k:table(k) for k in range(4,17)};rng=np.random.default_rng(1)
KS=range(4,17)
L={k:np.array([int(np.floor(r['size']+1e-9)) for r in T[k]]) for k in KS}
P0={k:np.array([r['p'] for r in T[k]]) for k in KS}
ROW={k:np.array([r['row'] for r in T[k]]) for k in KS}
def wlaw(w,anylimb=False):
    """next limb anywhere, but a stretch whose split raises the number of pairs counts as w places (anylimb: every limb stretch counts w)"""
    P={4:np.ones(1)};
    for k in range(4,16):
        ix={r['code']:i for i,r in enumerate(T[k+1])};q=np.zeros(len(T[k+1]))
        for p,r in zip(P[k],T[k]):
            A=read(r['code']);g=np.zeros(len(T[k+1]))
            for u,v in stretches(A):
                B=add(A,u,v);tip=len(A[u])==1 or len(A[v])==1
                new=pairs(B)>r['pairs'];g[ix[canon(B)]]+=w if (tip if anylimb else new) else 1.
            q+=p*g/g.sum()
        P[k+1]=q
    return P
Pw=wlaw(.48);print('w=1 equals the count',max(abs(wlaw(1.)[k]-P0[k]).max() for k in KS))
Pr={k:np.where(ROW[k],0,P0[k])/max(P0[k][~ROW[k]].sum(),1e-300) if (~ROW[k]).any() else None for k in KS}
n={k:int((E.k_t33==k).sum()) for k in KS};nc={k:int(((E.k_t33==k)&E.clear).sum()) for k in KS};nr={k:int(((E.k_t33==k)&~E.row).sum()) for k in KS};ncr={k:int(((E.k_t33==k)&E.clear&~E.row).sum()) for k in KS}
o={k:np.bincount(E.ix[E.k_t33==k],minlength=len(T[k])) for k in KS};oc={k:np.bincount(E.ix[(E.k_t33==k)&E.clear],minlength=len(T[k])) for k in KS}
lay=np.concatenate([L[k] for k in KS]);O=np.concatenate([o[k] for k in KS]);OC=np.concatenate([oc[k] for k in KS]);kk=np.concatenate([np.full(len(T[k]),k) for k in KS])
m=lay.max()+1
def bylayer(x): return np.bincount(lay,weights=x.astype(float),minlength=m).astype(int)
R=pd.DataFrame(dict(forms=bylayer(np.ones(len(lay))),clear=bylayer(OC>0),only_doubt=bylayer((O>0)&(OC==0)),notfound=bylayer(O==0)))
B=4000
def sim(P,N,extra=None):
    """not found per layer, B draws"""
    out=np.zeros((B,m),int)
    zs=[]
    for k in KS:
        if P[k] is None or N[k]==0: zs.append(np.ones((B,len(T[k])),bool));continue
        zs.append(rng.multinomial(N[k],P[k]/P[k].sum(),size=B)==0)
    Z=np.concatenate(zs,1)
    for l in range(m): out[:,l]=Z[:,lay==l].sum(1)
    return out
def col(S): 
    q=np.percentile(S,[2.5,97.5],axis=0);t=S.sum(1);return S.mean(0),q,t.mean(),np.percentile(t,[2.5,97.5])
res={}
for name,P,N in (('count_all',P0,n),('count_clear',P0,nc),('w48_all',Pw,n),('w48_clear',Pw,nc)):
    S=sim(P,N);mn,q,t,tq=col(S);res[name]=(mn,q,t,tq);R[name]=['%.1f [%d-%d]'%(a,b,c) for a,b,c in zip(mn,*q)]
# rows set aside: draw the non-row figures from the count without the row; the 13 rows themselves are found
for name,N in (('norow_all',nr),('norow_clear',ncr)):
    S=sim(Pr,N);S[:,3]-=13;mn,q,t,tq=col(S);res[name]=(mn,q,t,tq);R[name]=['%.1f [%d-%d]'%(a,b,c) for a,b,c in zip(mn,*q)]
pd.set_option('display.width',300);print(R.to_string())
print('totals',R[['forms','clear','only_doubt','notfound']].sum().to_dict())
for a in res: print(a,'expected not found in total %.0f [%d-%d]'%(res[a][2],*res[a][3]))
print('not found, by k');x=pd.DataFrame(dict(k=kk,nf=O==0,nc=OC==0)).groupby('k').agg(forms=('nf','size'),nf=('nf','sum'),nc=('nc','sum'))
ex=[];exw=[];exr=[]
for k in KS:
    ex.append(((1-P0[k])**n[k]).sum());exw.append(((1-Pw[k])**n[k]).sum());exr.append((((1-Pr[k])**nr[k])[~ROW[k]]).sum() if Pr[k] is not None else 0)
x['exp_count']=np.round(ex,1);x['exp_w48']=np.round(exw,1);x['exp_norow']=np.round(exr,1);x['n']=[n[k] for k in KS];x['n_clear']=[nc[k] for k in KS];x['nonrow']=[nr[k] for k in KS];x['exp_clear_count']=np.round([((1-P0[k])**nc[k]).sum() for k in KS],1);print(x.T.to_string())
nf=[(k,T[k][i]['code'],o[k][i],round(T[k][i]['size'],2),round(n[k]*T[k][i]['p'],2)) for k in KS if k<=12 for i in range(len(T[k])) if o[k][i]==0];print('not found up to 12',nf)
nf=[(k,T[k][i]['code'],o[k][i],round(T[k][i]['size'],2),round(n[k]*T[k][i]['p'],2)) for k in KS if k<=12 for i in range(len(T[k])) if oc[k][i]==0];print('not in a clear figure up to 12',len(nf));[print('  ',a) for a in nf]
pickle.dump(dict(R=R,x=x,res=res,o=o,oc=oc,L=L,Pw=Pw,P0=P0),open('work/map.pkl','wb'))
