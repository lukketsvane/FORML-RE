"""Watch the order of limbs in a sketch: is the new limb beside the last one? Expected 2 of the 2k-3 stretches if every stretch is equally likely."""
import sys,pickle,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from others import strokes,tree,sketches,S
from cubic import cubic
from joblib import Parallel,delayed
def follow(word,d,key):
    F=np.vstack([np.c_[s[0],s[1]] for s in d]).astype(float);prev=None;last=None;out=[]
    for j in range(1,len(d)+1):
        try: N,E,share=tree(strokes(d[:j],frame=F))
        except Exception: prev=None;last=None;continue
        if len(E)==0 or share<.98: prev=None;last=None;continue
        A,_=cubic(N,E,np.random.default_rng(j));X={int(r[0]):r[1:3] for r in N};T=[u for u in A if len(A[u])==1];k=len(T);P=np.array([X[u] for u in T]);new=None
        if prev is not None and k==prev[0]+1 and prev[0]>=3:
            D=np.hypot(*(prev[1][:,None]-P[None]).transpose(2,0,1));near=D.argmin(1)
            if D.min(1).max()<.06*S and len(set(near))==prev[0]:
                t=T[(set(range(k))-set(near)).pop()];q=A[t][0];z=[v for v in A[q] if v!=t];new=X[t];v=X[t]-X.get(q,X[t]);rec=[key,word,j,len(d),prev[0],int(any(len(A[v_])==1 for v_ in z)),float(np.hypot(*v))/S,float(np.arctan2(v[1],v[0])),-1,np.nan,np.nan,-1,-1,np.nan,np.nan]
                if last is not None:
                    s=T[int(np.hypot(*(P-last).T).argmin())];js=A[s][0];w=X[s]-X.get(js,X[s]);rec[8]=2 if js==q else int(js in A[q]);rec[9]=float(np.hypot(*w))/S;rec[10]=float(np.arctan2(w[1],w[0]))
                    if js in A[q] and js!=q:      # side taken and side left: is it a limb (1) or an inner stretch (0), and how long was it before the step
                        far=[v_ for v_ in z if v_!=js][0];oth=[v_ for v_ in A[js] if v_ not in (s,q)][0];ln={(int(a),int(b)):float(l) for a,b,l in E};g=lambda a,b:ln.get((a,b),ln.get((b,a),np.nan));rec[11]=int(len(A[far])==1);rec[12]=int(len(A[oth])==1);rec[13]=g(js,q)+g(q,far);rec[14]=g(js,oth)
                out.append(tuple(rec))
        last=new;prev=(k,P)
    return out
COL=['key','word','j','n','k','limb','len','dir','beside','len0','dir0','side','other','lside','lother']
def run(recs,pr=4): return pd.DataFrame(sum(Parallel(pr,batch_size=10)(delayed(follow)(*r) for r in recs),[]),columns=COL)
def p_beside(k,m): c=2/(2*k-3);return m+(1-m)*c
def fit_m(k,y):
    from scipy.optimize import minimize_scalar
    return minimize_scalar(lambda m:-np.log(np.where(y,p_beside(k,m),1-p_beside(k,m))).sum(),bounds=(0,.99),method='bounded').x
def report(H,rng,B=300):
    h=H[(H.beside>=0)&(H.k>=4)];
    for k,g in h.groupby('k'):
        if len(g)>=20: print(f'  k {k:2d} n {len(g):4d} beside the last {np.mean(g.beside==1):.3f} (chance {2/(2*k-3):.3f}) on the last {np.mean(g.beside==2):.3f} (chance {1/(2*k-3):.3f})')
    y=lambda q:(q.beside==1).to_numpy();m=fit_m(h.k.to_numpy(float),y(h));G=h.groupby('key').indices;K=list(G);b=[]
    for _ in range(B): q=h.iloc[np.concatenate([G[K[i]] for i in rng.integers(len(K),size=len(K))])];b.append(fit_m(q.k.to_numpy(float),y(q)))
    print('m seen in the order of strokes %.3f (%.3f to %.3f), steps %d, sketches %d'%(m,*np.percentile(b,[2.5,97.5]),len(h),len(K)));l=np.log(h.len.clip(lower=.01));l0=np.log(h.len0.clip(lower=.01))
    for n,q in (('beside',h.beside==1),('elsewhere',h.beside==0)): a=np.abs((h.dir-h.dir0+np.pi)%(2*np.pi)-np.pi);print('  length against the last limb, r =',n,round(np.corrcoef(l[q],l0[q])[0,1],3),'median turn between them, degrees',round(np.degrees(a[q].median()),1),'n',int(q.sum()))
    return m,np.percentile(b,[2.5,97.5]),len(h)
if __name__=='__main__':
    T=pd.read_parquet('work/o_sketch.parquet');K=set(T[(T.k>=5)&(T.share>=.98)].key);ks=[(w,d,q) for w,d,q in sketches(60) if q in K and len(d)>=3];O=pd.DataFrame(pickle.load(open('work/o_history.pkl','rb')),columns=['s','word','j','n','k','limb','len']);c=O.groupby('s').size();ks=[ks[i] for i in c[c>=2].index];print('sketches to follow',len(ks));H=run(ks);H.to_parquet('work/o_order.parquet');report(H,np.random.default_rng(0))
