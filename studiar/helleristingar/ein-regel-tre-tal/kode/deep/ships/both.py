"""the ships of both halves together, once the second had been opened: the numbers in the text"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from table import *
from stats import *
import os
def tab(h):
    f=f'deep/ships/t{h}.pkl'
    if not os.path.exists(f): table(h).to_pickle(f)
    return pd.read_pickle(f)
if __name__=='__main__':
    S=scenes();ok=set(everything().query('ok').id);T=[good(tab(h)[lambda q:q.id.isin(ok)]) for h in (0,1)]
    for nm,t in (('half 0',T[0]),('half 1',T[1]),('both',pd.concat(T,ignore_index=True))):
        m=onrocks(t,S);f=lambda q:[slope(q,y) for y in('gp','n','post','br','hh')];v=f(m);b=boot(m,f)
        print(nm,len(t),'read,',len(m),'in',m.scene.nunique(),'drawings on',m.rock.nunique(),'rocks');print('  gap n post breadth height',np.round(v,3),b.round(2).tolist());print('  twice as long',(2**np.array(v)).round(2),(2**b).round(2).tolist())
        q=t[t.n>=8];r=beside(q.c);print('  beside',len(r),r.mean().round(3),(1.96*r.std()/len(r)**.5).round(3),'two on',beside(q.c,2).mean().round(3))
        rng=np.random.default_rng(1);z=t[t.n>=6];s=[(lambda d:d.std(ddof=1)/d.mean())(np.diff(np.sort(rng.random(n)))) for n in z.n];print('  spread of gaps',len(z),z.cv.median().round(3),'thrown',np.median(s).round(2));e=t[t.n>=4];print('  even',(e.n%2==0).sum(),len(e),'strokes',t.n.quantile([0,.1,.25,.5,.75,.9,1]).tolist())
    m.to_pickle('deep/ships/m_both.pkl')
