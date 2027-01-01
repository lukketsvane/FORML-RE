"""Recut figures at Aspeberget: how many new limbs, where, and are they put beside each other? Exact chance if every stretch of the older figure were equally likely."""
import sys,json;sys.path.insert(0,'work')
from stone_fit import *
if __name__=='__main__':
    T=[];K={}
    for i,r in enumerate(R): o,k=one(i,r);T+=o;K[i]=k
    side=[t for t in T if t['kind']=='side' and t['limb']];tip=[t for t in T if t['kind']=='tip' and t['limb']]
    # every new limb is held against the stretches of the older figure, so k is that of the older figure
    n=np.zeros(1);n[0]=1.;e=0.
    seen={}
    for t in side: seen[t['i']]=seen.get(t['i'],0)+1
    for i,m in seen.items():
        for q in range(m):
            p=(K[i]-3)/(2*K[i]-3) if K[i]>2 else 0.;e+=p;n=np.convolve(n,[1-p,p])
    x=sum(t['inner'] for t in side);pr=min(1.,2*min(n[:x+1].sum(),n[x:].sum()));r=dict(recuttings=len(R),recuttings_with_new_limbs=len(seen),new_limbs=len(side),lengthened_tips=len(tip),inner=int(x),inner_by_equal_chance=round(e,2),p_two_sided=round(float(pr),3),more_than_one=sum(m>1 for m in seen.values()),limbs_in_those=sum(m for m in seen.values() if m>1));print(r);print(seen);json.dump(r,open('work/recut.json','w'))
