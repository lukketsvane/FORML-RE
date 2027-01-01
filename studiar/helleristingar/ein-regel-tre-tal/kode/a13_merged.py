"""Price of a mirror when joints in doubt are kept as joints of many branches (reading c1.0). Strata: limbs and joint sizes. Rows (all joints on one line) aside."""
import sys;sys.path.insert(0,'work')
import pickle,numpy as np,pandas as pd
from mlib import *
O=pickle.load(open('work/merged.pkl','rb'));KS=range(8,13)
IX={};ST={};X=[]
for k in KS:
    for r in O[k]:
        if r['line']: continue
        s=ST.setdefault((k,r['sizes']),[]);IX[(k,r['code'])]=((k,r['sizes']),len(s));s.append((r['size'],r['tips'],r['size']-r['tips']))
ST={a:np.array(b) for a,b in ST.items() if len(set(b))>1};names=list(ST);pos={a:i for i,a in enumerate(names)}
def prep(k,code,place):
    mm={c:canon(read(c)) for c in set(code)};o=[]
    for a,c,p in zip(k,code,place):
        q=IX.get((a,mm[c]))
        if q and q[0] in pos: o.append((pos[q[0]],q[1],p,a))
    o=pd.DataFrame(o,columns=['st','i','place','k']);g=pd.factorize(o.place)[0];N=np.zeros((g.max()+1,len(names)));V=np.zeros((g.max()+1,3));np.add.at(N,(g,o.st.values),1);np.add.at(V,g,np.array([ST[names[s]][i] for s,i in zip(o.st,o.i)]));return N,V
def solve(n,S,cols,th=None):
    th=np.full(len(cols),np.log(.5)) if th is None else th.copy();J=np.nonzero(n)[0]
    for _ in range(50):
        g=S[cols].copy();H=1e-9*np.eye(len(cols))
        for j in J:
            Y=ST[names[j]][:,cols];l=Y@th;l-=l.max();p=np.exp(l);p/=p.sum();mu=p@Y;g-=n[j]*mu;H+=n[j]*((Y*p[:,None]).T@Y-np.outer(mu,mu))
        d=np.clip(np.linalg.solve(H,g),-1,1);th+=d
        if abs(d).max()<1e-8: break
    return th
def fit(name,N,V,B=200,seed=5):
    out=[];rng=np.random.default_rng(seed)
    for cols in([0],[1,2]):
        th=solve(N.sum(0),V.sum(0),cols);b=[]
        for _ in range(B): w=np.bincount(rng.integers(len(N),size=len(N)),minlength=len(N)).astype(float);b.append(solve(w@N,w@V,cols,th))
        q=np.exp(np.percentile(b,[2.5,97.5],axis=0));out+=[(np.exp(th[j]),q[0][j],q[1][j]) for j in range(len(cols))]
    print('%-26s all mirrors %.3f [%.3f-%.3f] | same-joint %.3f [%.3f-%.3f] | deeper %.3f [%.3f-%.3f]'%(name,*out[0],*out[1],*out[2]),'| n',int(N.sum()),'places',len(N),flush=True);return out
if __name__=='__main__':
    R=pd.read_pickle('work/more.pkl');R=R[R.kr.between(8,12)];fit('count drawings, as read',*prep(R.kr,R.c10,np.arange(len(R))))
    E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(8,12)];E['place']=E.place.astype(str)
    G=dict(all=E,painted=E[E.technique=='painting'],people=E[E.mclass=='anthropomorph'],no_brandberg=E[E.country!='NA'],only_doubtful=E[~E.clear],caprid=E[E.mclass=='caprid'],quadruped_other=E[E.mclass=='quadruped_other'],ship=E[E.mclass=='bronze_age_ship'],geometric=E[E.mclass.isin(['geometric','geometric_spiral'])],sun_wheel=E[E.mclass=='sun_wheel'],stupa=E[E.mclass=='stupa'],scene=E[E.mclass=='scene_composite'],shing_nala=E[E.site.astype(str).str.contains('Shing Nala')])
    for a,x in G.items():
        try:
            N,V=prep(x.k_t33,x['c1.0'],x.place if x.place.nunique()>7 else np.arange(len(x)));fit(a,N,V,B=200 if len(x)<4000 else 120)
        except Exception as e: print(a,'failed',e)
