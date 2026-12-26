"""The same with every class that has two forms or more, on rock and on other things: living bodies, chairs, sketches, signs, blots, drawings of known form."""
import sys;sys.path.insert(0,'work')
import pickle,numpy as np,pandas as pd
from collections import defaultdict
from mlib import *
O=pickle.load(open('work/merged.pkl','rb'));KS=range(6,13)
def stock(A): return tuple(sorted((len(A[u]),sum(len(A[v])==1 for v in A[u])) for u in A if len(A[u])>1))
S0=defaultdict(list);KEY={}
for k in KS:
    for r in O[k]: s=(k,stock(read(r['code'])));KEY[(k,r['code'])]=(s,len(S0[s]));S0[s].append((r['size']-r['tips'],r['code']))
PR={s:(lambda d:(2.**-d)/(2.**-d).sum())(np.array([a for a,_ in v])) for s,v in S0.items() if len(v)>1}
CN={}
def cn(c):
    if c not in CN: CN[c]=canon(read(c))
    return CN[c]
def tab(k,c):
    d=defaultdict(lambda:None);miss=0
    for a,b in zip(k,c):
        q=KEY.get((int(a),cn(b))) if isinstance(b,str) else None
        if q is None: miss+=1;continue
        if q[0] in PR:
            if d[q[0]] is None: d[q[0]]=np.zeros(len(PR[q[0]]),int)
            d[q[0]][q[1]]+=1
    return d,miss
def G(o,p): e=o.sum()*p;m=o>0;return 2*(o[m]*np.log(o[m]/e[m])).sum(),np.abs(o-e).sum()/2
def run(name,k,c,B=400,seed=3,law=None):
    d,miss=tab(k,c);P=law or PR;n=sum(o.sum() for o in d.values())
    if n<30: print(name,n,'too few');return d
    x=np.array([G(o,P[s]) for s,o in d.items()]).sum(0);rng=np.random.default_rng(seed);b=np.array([np.array([G(rng.multinomial(o.sum(),PR[s]),PR[s]) for s,o in d.items()]).sum(0) for _ in range(B)])
    print(f'{name:28s} n {n:5d} classes {len(d):3d} | to change of 100: {100*x[1]/n:5.1f} luck {100*b[:,1].mean()/n:5.1f} | G {x[0]:7.1f} luck {b[:,0].mean():7.1f} sd {b[:,0].std():5.1f} p {((b[:,0]>=x[0]).sum()+1)/(B+1):.3f}',flush=True);return d
if __name__=='__main__':
    print('classes with two forms or more',len(PR));E=pd.read_pickle('work/E.pkl');E=E[E.k_t33.between(6,12)];M=lambda *a:E.mclass.isin(a)
    for a,x in {'rock, all':E,'rock, clear':E[E.clear],'painted':E[E.technique=='painting'],'people':E[M('anthropomorph')],'goats':E[M('caprid')],'other four-legged':E[M('quadruped_other')],'ships':E[M('bronze_age_ship')]}.items(): run(a,x.k_t33,x['c1.0'])
    run('rock, merged at 1.5',E.k_t33,E['c1.5'])
    for f,a in (('o_organisms_open','living bodies'),('o_chairs_open','chairs'),('o_sketch_open','sketches'),('signs_sym','signs')):
        q=pd.read_parquet(f'work/{f}.parquet');print(f,len(q),q.columns.tolist()[:18])
        c='c1.0' if 'c1.0' in q else None
        if c: q=q[q.k_t33.between(6,12)];run(a,q.k_t33,q[c])
