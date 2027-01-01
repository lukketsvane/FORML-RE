"""One line a ship: its strokes. table(half) reads one half."""
import sys,time;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from read2 import *
def table(half,cls=('bronze_age_ship',),limit=None):
    also_atlas();d=everything();d=d[d.ok&(d.half2==half)&d.mclass.isin(cls)&(d.k>=5)&~d.id.isin(AVOID)];L=limbs();G=dict(list(L[L.id.isin(set(d.id))].groupby('id')));o=[]
    for f in d.id[:limit]:
        try: r=strokes(f,G[f])
        except Exception as e: r=None
        if r: r.pop('xy');r['id']=f;o.append(r)
    t=pd.DataFrame(o).merge(d[['id','k','form','pairs','clear','solid','source','site','rock','country','region','period','mclass','holes','rough','share','ink','area','lat','lon','maxr','w','h','technique']].rename(columns={'w':'W','h':'Hh'}),on='id')
    t['cv']=[np.std(np.diff(c),ddof=1)/np.mean(np.diff(c)) if len(c)>2 else np.nan for c in t.c];t['hcv']=[np.std(h)/np.mean(h) for h in t.h];t['wcv']=[np.std(h)/np.mean(h) for h in t.w];t['gap']=[np.mean(np.diff(c)) if len(c)>1 else np.nan for c in t.c]
    return t
if __name__=='__main__':
    a=time.time();t=table(0);t.to_pickle('deep/ships/t0.pkl');print(len(t),time.time()-a);b=table(0,('stone_age_boat',));b.to_pickle('deep/ships/b0.pkl');print(len(b));print(t.n.describe())
