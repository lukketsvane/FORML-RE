import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
import numpy as np,pandas as pd
def good(t): return t[(t.hcv<.45)&(t.wcv<.5)&(t.rough<1.6)&(t.n<=t.comb*1.8+1)].copy()
def onrocks(t,s):
    """ships with a comb that stand in one drawing with others, lengths in the drawing's own measure"""
    s=s.assign(big=np.maximum(s.x1-s.x0,s.y1-s.y0));m=t.merge(s[['id','scene','big']],on='id');m=m[m.groupby('scene').id.transform('size')>1].copy()
    m['len']=m.L*m.big;m['gp']=[np.median(np.diff(c)) for c in m.c]*m.big;m['hh']=[np.median(h) for h in m.h]*m.big;m['br']=[np.median(h) for h in m.w]*m.big;m['post']=np.maximum(m.postl,m.postr)*m.big;return m
def slope(q,y,x='len'):
    """how y goes with x among the ships of one drawing: 1 = in step, 0 = not at all"""
    q=q[q[y]>0];q=q[q.groupby('scene').id.transform('size')>1];a=np.log(q[y].values.astype(float));b=np.log(q[x].values.astype(float));g=pd.factorize(q.scene)[0];n=np.bincount(g);a=a-(np.bincount(g,a)/n)[g];b=b-(np.bincount(g,b)/n)[g];return (a*b).sum()/(b*b).sum()
def boot(q,f,B=400,seed=0):
    rng=np.random.default_rng(seed);by=[g for _,g in q.groupby('rock')];o=[]
    for _ in range(B): o.append(f(pd.concat([by[i].assign(scene=by[i].scene+f'_{k}') for k,i in enumerate(rng.integers(0,len(by),len(by)))])))
    return np.percentile(o,[2.5,97.5],axis=0)
def r1(d,l=1): e=np.log(d);e=e-e.mean();return (e[l:]*e[:-l]).sum()/(e*e).sum()
def beside(C,l=1,seed=0,N=30):
    """how far a gap goes with the gap beside it, over the same gaps shuffled in the same ship"""
    rng=np.random.default_rng(seed);return np.array([r1(d,l)-np.mean([r1(rng.permutation(d),l) for _ in range(N)]) for d in map(np.diff,C) if np.ptp(d)>0 and len(d)>l+2])
