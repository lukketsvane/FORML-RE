"""Is it only animals that are rows in the Syunik book? Clear figures by class, book by book; six limbs and all."""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E=E[E['c1.0']==E.cub_t33];s=E.source.astype(str)
P0={k:LAW[k][0] for k in K}
def show(n,q,B=300):
    if len(q)<12: print(f'  {n:34s} n {len(q)}');return
    r=kind(n,q,'by',B)[1] if len(q)>=20 else None
    rows=(np.array([PAIR[k][IX[k][c]] for k,c in zip(q.k_t33.astype(int),q.cub_t33)])==2);ex=np.array([LAW[int(k)][0] for k in q.k_t33])
    a=q[q.k_t33==6];three=sum(PAIR[6][IX[6][c]]==3 for c in a.cub_t33)
    print(f"  {n:34s} n {len(q):4d} | rows {100*rows.mean():3.0f} of 100, by the count {100*ex.mean():3.0f} | w "+(f"{r['w']:.2f} [{r['lo']:.2f} {r['hi']:.2f}]" if r else '-')+f" | six limbs: {three} of {len(a)}",flush=True)
an=['caprid','quadruped_other']
print(E[s=='armenia-syunik'].mclass.value_counts().to_dict())
for b,pat in (('Syunik','^armenia-syunik$'),('Geghama','geghama'),('Altai','altai|kalbak|kyzyl'),('Indus','manp|hodar|thalpan|indus')):
    q=E[s.str.contains(pat)];print(b,len(q),q.source.value_counts().to_dict())
    show('goats',q[q.mclass=='caprid']);show('other four-legged',q[q.mclass=='quadruped_other']);show('not four-legged',q[~q.mclass.isin(an)]);show('people',q[q.mclass=='anthropomorph']);show('neither',q[~q.mclass.isin(an+['anthropomorph'])]);show('six and seven only, goats',q[(q.mclass=='caprid')&q.k_t33.between(6,7)])
show('rock, not four-legged, not ships',E[~E.mclass.isin(an+['bronze_age_ship'])])
