"""Is the accent the rocks' or the tracer's? The share of rows (ships and boats left out) source by source within one rock art, and kind by kind across rock arts."""
import sys,json;sys.path.insert(0,'work')
from accents import *
D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=A[(A['c1.0']==A.cub_t33)&(A.family!='vessel')]
def show(n,q,B=300):
    if len(q)<25: return
    r=one(q,B=B);print(f"   {n[:44]:44s} n {r['n']:4d}/{r['sites']:3d} rows {100*r['w']:3.0f} [{100*r['lo']:.0f}-{100*r['hi']:.0f}]",flush=True);return r
R={}
for c,p in (('SE','Nordic Bronze Age'),('NO','Nordic Bronze Age'),('NO','Nordic Stone Age (Hunter-Gatherer)'),('SE','Nordic Stone Age (Hunter-Gatherer)'),('AM','Bronze Age – Early Iron Age'),('RU','Bronze Age – Early Iron Age'),('PK','Bronze Age – Historic'),('US','Pre-Contact North America'),('NA','Later Stone Age (Brandberg rock painting tradition)'),('IN','Mesolithic – Chalcolithic'),('AU','Holocene')):
    q=E[(E.country==c)&(E.period==p)];print('==',c,p,len(q))
    for s,n in q.source.value_counts().items():
        r=show(s,q[q.source==s])
        if r: R[f'{c}|{p}|{s}']={k:r[k] for k in ('n','sites','w','lo','hi')}
print('\n== goats only, by country and period');G=E[E.mclass=='caprid']
for (c,p),n in G.groupby(['country','period']).size().sort_values(ascending=False).items():
    r=show(f'{c} {p}',G[(G.country==c)&(G.period==p)])
    if r: R[f'goats|{c}|{p}']={k:r[k] for k in ('n','sites','w','lo','hi')}
print('\n== other four-legged only');G=E[E.mclass=='quadruped_other']
for (c,p),n in G.groupby(['country','period']).size().sort_values(ascending=False).items():
    r=show(f'{c} {p}',G[(G.country==c)&(G.period==p)])
    if r: R[f'four-legged|{c}|{p}']={k:r[k] for k in ('n','sites','w','lo','hi')}
print('\n== people only');G=E[E.mclass=='anthropomorph']
for (c,p),n in G.groupby(['country','period']).size().sort_values(ascending=False).items():
    r=show(f'{c} {p}',G[(G.country==c)&(G.period==p)])
    if r: R[f'people|{c}|{p}']={k:r[k] for k in ('n','sites','w','lo','hi')}
json.dump(R,open('work/tracers.json','w'),indent=1,default=float)
