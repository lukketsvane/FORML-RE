"""Fourth sealed test. a: how many different forms do carvings with 13 to 16 limbs use? b: chairs. Run once with the argument open."""
import sys,json,glob,os;sys.path.insert(0,'work')
from base import *;from fig_count import forks;from joblib import Parallel,delayed
K4=range(13,17);W=.17;B=20000
P={k:law(k,cubic=True) for k in range(6,17)};ONE4={k:np.array([forks(c)==2 for c in forms(k,True)],float) for k in range(6,17)};M={k:(1-W)*P[k]+W*ONE4[k] for k in P}
def draws(N,Q,rng): return {k:(rng.multinomial(N[k],Q[k],size=B)>0).sum(1) for k in N}
def number():
    D=pd.read_parquet('work/D.parquet',columns=['share','media_type','mclass','dup','k_t33']);E=D[usable(D)&~D.dup];n=E.k_t33.value_counts();return {k:int(n[k]) for k in K4}
def expect(N,rng):
    o={}
    for name,Q in (('count',P),('rows',M),('equal',{k:np.ones(len(P[k]))/len(P[k]) for k in P}),('yule',grow(0.,16))):
        d=draws(N,Q,rng);t=sum(d.values());o[name]={**{str(k):[float(d[k].mean()),*map(float,np.quantile(d[k],[.025,.975]))] for k in N},'all':[float(t.mean()),*map(float,np.quantile(t,[.025,.975]))]}
    return o
def score(o,Q):
    u=-sum(x.sum()*np.log(len(x)) for x in o.values());s=sum((x[x>0]*np.log(x[x>0]/x.sum())).sum()-(min((x>0).sum()+1,len(x))-1)/2 for x in o.values());return (loglik(o,Q)-u)/(s-u)
def chair(f):
    from chairs import silhouette;from final import measure;from cubic import reading
    r=silhouette(f)
    if r is None: return None
    b,share,edge=r;d=dict(id=os.path.basename(f)[7:-7],share=share,edge=edge)
    if share<.8 or edge>.02: return d
    m=measure(b,lims=False)['m'][.033];d['k_t33']=m['k'];d['cub_t33'],d['forks'],_,d['split']=reading(m['N'],m['E'],np.random.default_rng(0));return d
def noise(O,L,rng,B=4000):
    n=sum(o.sum() for o in O.values());return np.array(sum(abs(rng.multinomial(int(o.sum()),L[k],size=B)-o.sum()*L[k]).sum(1)/2 for k,o in O.items() if o.sum())/n)
if __name__=='__main__':
    rng=np.random.default_rng(4);N=number();E0=expect(N,rng);print('figures with 13 to 16 limbs',N)
    for n,v in E0.items(): print(f'{n:6s}','  '.join(f"{k}: {x[0]:.1f} [{x[1]:.0f}-{x[2]:.0f}]" for k,x in v.items()))
    pre={k:rng.multinomial(N[k],M[k],size=400) for k in (13,14)};S=[score({k:pre[k][i].astype(float) for k in pre},M) for i in range(400)];C=[score({k:pre[k][i].astype(float) for k in pre},P) for i in range(400)];print('score at 13 and 14 limbs if the count with rows is true: rows %.3f [%.3f-%.3f], count alone %.3f'%(np.mean(S),*np.quantile(S,[.025,.975]),np.mean(C)))
    print('one-axis share at 13 to 16 limbs: count %.3f, with rows %.3f'%tuple(sum(N[k]*(Q[k]*ONE4[k]).sum() for k in N)/sum(N.values()) for Q in (P,M)))
    if sys.argv[1:]!=['open']: sys.exit()
    D=pd.read_parquet('work/D.parquet',columns=['share','media_type','mclass','dup','k_t33','cub_t33','source','site','half']);E=D[usable(D)&~D.dup&D.k_t33.between(13,16)]
    O={k:np.bincount([index(k,True)[c] for c in E.cub_t33[E.k_t33==k]],minlength=len(P[k])).astype(float) for k in K4};f={k:int((O[k]>0).sum()) for k in K4};out=dict(N=N,expected=E0,found=f,found_all=sum(f.values()))
    out['one_axis']=float(sum((O[k]*ONE4[k]).sum() for k in K4)/sum(N.values()));o={k:O[k] for k in (13,14)};out['score_rows']=float(score(o,M));out['score_count']=float(score(o,P));print('found',f,'in all',out['found_all'],'| one axis',round(out['one_axis'],3),'| score 13 and 14: rows',round(out['score_rows'],3),'count',round(out['score_count'],3))
    from chairs import SRC
    R=[r for r in Parallel(4,batch_size=16)(delayed(chair)(f) for f in sorted(glob.glob(SRC+'/*.png'))) if r];C=pd.DataFrame(R);C.to_parquet('work/o_chairs.parquet');U=C[C.k_t33.notna()].astype(dict(k_t33=int));Q=U[U.k_t33.between(6,12)];T=tab(U);x=noise(T,LAW,rng);m=misplaced(T,LAW)
    out['chairs']=dict(photographs=len(C),usable=len(U),n=len(Q),k={int(a):int(b) for a,b in U.k_t33.value_counts().sort_index().items()},alpha=fit_alpha(T),misplaced=float(m),chance=float(x.mean()),chance95=float(np.quantile(x,.95)),count=float(explained(T,LAW)),yule=float(explained(T,grow(0.,12))),six=[int(v) for v in T[6]],six_forms=list(forms(6,True)))
    print('chairs',{a:b for a,b in out['chairs'].items()});json.dump(out,open('work/fourth.json','w'),indent=1)
