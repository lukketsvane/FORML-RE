"""Thickness of the chairs with 6 to 12 limbs, and the view they are seen in."""
import sys;sys.path.insert(0,'work')
from lib import *
from chairs import silhouette,SRC
from skel2 import Tree,body
from final import TAU,S
C=pd.read_parquet('work/o_chairs_open.parquet');C=C[C.k_t33.between(6,12)].copy();o=[]
for x in C.id:
    b,s,e=silhouette(f'{SRC}/objekt_{x}_nn.png');t=Tree(body(b.astype(np.uint8),2)[0]);t.prune(TAU*S,1.);o.append(max(t.N[u,2] for u in t.inc if t.inc[u])/S)
C['maxr']=o;C.to_parquet('work/chairs_thick.parquet');c=C['c1.0']==C.cub_t33;print(len(C),'median half-breadth all %.3f clear %.3f'%(C.maxr.median(),C.maxr[c].median()))
