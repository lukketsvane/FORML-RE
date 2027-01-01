"""Claim 1. w for each kind, clear and strict cut, with four kinds of 95 per cent limits."""
import sys,re,json,time;sys.path.insert(0,'work')
from data import *
B=4000;R={}
def boots(X,B,r):
    n=len(X);W=r.multinomial(n,np.ones(n)/n,size=B).astype(np.float32);N=W@X;return fitw(N)[0]
def limits(w): return [float(x) for x in np.percentile(w,[2.5,97.5])]
def profile(o):
    L=o@LOGLAW.T;x,v=peak(L,LG);ok=LG[(L>=v[0]-1.9207)];return [float(np.exp(ok.min())),float(np.exp(ok.max()))]
def table(q,key):
    k=q[key].to_numpy(str);_,i=np.unique(k,return_inverse=True);X=np.zeros((i.max()+1,NF),np.float32);np.add.at(X,(i,q.f.to_numpy()),1);return X
D=load();D['base']=D.source.astype(str)+'|'+D.site.str.replace(r',?\s*pp?\.\s*[\dIVXLC,\-–; ]+(?=\))','',regex=True);D['src']=D.source.astype(str)
print('places',D.place.nunique(),'places with page numbers taken off',D.base.nunique(),'sources',D.src.nunique());x=D[D.place!=D.base];print(x.source.value_counts().head(12).to_dict())
G=groups(D);r=np.random.default_rng(20);t0=time.time()
print(f"{'kind':24s} {'cut':6s} {'n':>5s} {'places':>6s} {'w':>7s}  by place        | by place, pages joined (number) | by source (number)     | figures one by one (likelihood)")
for n,q in G.items():
    for cut in ('clear','strict'):
        c=q[q[cut]];X=table(c,'place');o=X.sum(0).astype(float);w=float(fitw(o)[0][0]);d=dict(n=int(o.sum()),places=len(X),w=w,place=limits(boots(X,B,r)),lik=profile(o))
        s=f"{n:24s} {cut:6s} {d['n']:5d} {len(X):6d} {w:7.3f}  {d['place'][0]:6.3f}-{d['place'][1]:<8.3f} | "
        if 'base' in c:
            for key in ('base','src'):
                Y=table(c,key);d[key+'_n']=len(Y);d[key]=limits(boots(Y,B,r)) if len(Y)>2 else None;s+=(f"{d[key][0]:6.3f}-{d[key][1]:<8.3f}" if d[key] else '    -          ')+f" ({len(Y):4d})     | "
        else: s+=' '*48
        print(s+f"{d['lik'][0]:6.3f}-{d['lik'][1]:.3f}",flush=True);R[n+'|'+cut]=d
json.dump(R,open('work/fit1.json','w'),indent=1);print(round(time.time()-t0,1),'s')
