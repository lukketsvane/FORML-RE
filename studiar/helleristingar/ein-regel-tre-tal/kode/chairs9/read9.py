"""Ninth sealed test: chairs from six other museums, before and since 1925. Run once, after the predictions are published, with the argument open. Without it only the numbers of chairs are told."""
import sys,os,json,glob;sys.path[:0]=['work',os.path.dirname(os.path.abspath(__file__))]
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,cv2
from choose import choose
CUT='ext/museum/cut/';YEAR=1925
def load():
    o=[]
    for x in choose()[0]:
        f=CUT+f"{x['museum']}_{x['id']}"
        if not os.path.exists(f+'.json'): continue
        r=json.load(open(f+'.json'));x['why']='no shape' if r is None else 'in pieces' if r[0]<.8 else 'touches the edge' if r[1]>.02 else 'in doubt' if r[2]>.2 else 'ok';o.append(x)
    d=pd.DataFrame(o);d['new']=d.y0>=YEAR;return d
def alone(d):
    """chairs whose shapes cover each other by 93 of 100 are one chair"""
    B=np.array([cv2.resize(255-cv2.imread(CUT+f'{m}_{i}.png',0),(128,128),interpolation=cv2.INTER_AREA).ravel()>127 for m,i in zip(d.museum,d.id)],np.float32);I=B@B.T;a=B.sum(1);U=a[:,None]+a[None]-I;J=I/U;keep=np.ones(len(d),bool)
    for i in range(len(d)):
        if keep[i]: j=np.nonzero(J[i,i+1:]>=.93)[0]+i+1;keep[j]=False
    return keep
if __name__=='__main__':
    d=load();print(d.groupby(['museum','why']).size().unstack(fill_value=0).to_string());d=d[d.why=='ok'].reset_index(drop=True);d=d[alone(d)].reset_index(drop=True);print('single chairs, each once:',len(d),'before',(~d.new).sum(),'since',d.new.sum())
    if sys.argv[1:]!=['open']: sys.exit()
    from base import *;from weight import *;from final import measure;from cubic import reading;from openothers import three;from square import mirror;from joblib import Parallel,delayed
    def one(m,i): b=(cv2.imread(CUT+f'{m}_{i}.png',0)<128).astype(np.uint8);z=measure(b,lims=False)['m'][.033];c=reading(z['N'],z['E'],np.random.default_rng(0));return (z['k'],c[0],*three(z['N'],z['E']),mirror(b))
    d[['k','cub','c1','c15','c2','sym']]=Parallel(4,batch_size=8)(delayed(one)(m,i) for m,i in zip(d.museum,d.id));d.to_pickle('work/chairs9.pkl');c=d[d.k.between(6,12)].copy();c['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(c.k,c['cub'])];c['side']=c.sym<.85;rowp={k:float(LAW[k][PAIR[k]==2].sum()) for k in K};rng=np.random.default_rng(9)
    V=lambda q:vec(q.rename(columns={'cub':'cub_t33','k':'k_t33'}));w=lambda X:float(W[best(X)])
    def lot(q,B=2000): H=np.array([V(q.iloc[[i]]) for i in range(len(q))]);return np.array([w(rng.multinomial(len(H),np.ones(len(H))/len(H))@H) for _ in range(B)])
    def tell(n,q): r=int((q.pairs==2).sum());e=sum((q.k==k).sum()*rowp[k] for k in K);s=q[q.k==6];print(f'{n:28s} {len(q):4d} chairs, rows {r} for {e:.1f}, a fork weighs {w(V(q)):.2f}, with six limbs {int((s.pairs==2).sum())} rows of {len(s)}');return r,e,s
    a,b=c[~c.new],c[c.new];ra,rb=tell('before 1925',a),tell('since 1925',b);A,B=lot(a),lot(b);print('limits before',np.percentile(A,[2.5,97.5]).round(2),'since',np.percentile(B,[2.5,97.5]).round(2));wa,wb=w(V(a)),w(V(b));sa,sb=(ra[2].pairs==2).mean(),(rb[2].pairs==2).mean();x,y=tell('before, from the side',a[a.side]),tell('since, from the side',b[b.side]);tell('before, square on',a[~a.side]);tell('since, square on',b[~b.side]);ga,gb=(x[0]-x[1])/max(1,a.side.sum()),(y[0]-y[1])/max(1,b.side.sum())
    P=[('1',np.percentile(A,2.5)>1,f'{wa:.2f}, lower limit {np.percentile(A,2.5):.2f}'),('2',.6<=wb<=1.8,f'{wb:.2f}'),('3',wa>=1.25*wb,f'{wa/wb:.2f} times'),('4',sb-sa>=.10,f'{100*sa:.0f} and {100*sb:.0f} of 100'),('5',gb>ga,f'{100*ga:.0f} and {100*gb:.0f} of 100 from the count')]
    for n,ok,s in P: print('prediction',n,'HELD' if ok else 'FELL',s)
