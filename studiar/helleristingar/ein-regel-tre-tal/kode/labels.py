"""Ships filed under other names: how far do they move the kinds? The same numbers with all rock art from the North left out, where a ship is often called something else."""
import sys,json;sys.path.insert(0,'work')
from accents import *
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=A[A['c1.0']==A.cub_t33]
NORTH=E.country.isin(['SE','NO','DK','FI'])
print('from the North, clear',int(NORTH.sum()),'of',len(E));R={}
def show(n,q):
    q=q.reset_index(drop=True);O=tab(q);s=best(O)[0];r=np.random.default_rng(1);c=np.array([0,1.,0]);w=w2(O);v=dict(n=len(q),share=[float(x) for x in s],off=off(O,s),off_count=off(O,c),chance_count=chance(O,c,r,120),rows=w,off_rows=off(O,np.array([0,1-w,w])));ln={k:(100*O[k][np.atleast_1d(ONE_[k])].sum()/O[k].sum(),int(O[k].sum())) for k in KK if O[k].sum()>=15};v['line']={k:x[0] for k,x in ln.items()};R[n]=v
    print(f"{n:34s} n {len(q):5d}  ends/anywhere/again {100*s[0]:.0f}/{100*s[1]:.0f}/{100*s[2]:.0f} off three {v['off']:.1f}  off the count {v['off_count']:.1f} ({v['chance_count']:.1f})  rows alone {100*w:.0f} off {v['off_rows']:.1f} | "+' '.join(f'{k}:{a:.0f}({b})' for k,(a,b) in ln.items()),flush=True)
for n,m in (('all',E.k_t33>0),('people',E.mclass=='anthropomorph'),('painted',E.technique=='painting'),('four-legged',E.mclass=='quadruped_other'),('geometric',E.mclass=='geometric'),('goats',E.mclass=='caprid'),('ships and boats',E.family=='vessel'),('ships',E.mclass=='bronze_age_ship'),('unclassified',E.mclass=='unclassified_motif')):
    if m.sum()<20: print(n,'too few',int(m.sum()));continue
    show(n,E[m])
    if (m&~NORTH).sum()>=20: show(n+', not the North',E[m&~NORTH])
json.dump(R,open('work/labels.json','w'),indent=1,default=float)
