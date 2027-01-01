"""Contact sheets: clear mammals and other animals with their middle line, pairs marked, so that one can see what the pairs are."""
import sys;sys.path.insert(0,'work')
from lib import *
import cv2,json;cv2.setNumThreads(1)
from others import organism
from skel2 import Tree,body
from final import TAU,S
M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.k_t33.between(6,12)&(M['c1.0']==M.cub_t33)];which=sys.argv[1]
q=M[M.set.str.contains('mammal')] if which=='mammal' else M[~M.set.str.contains('mammal|plant')];q=q.copy();q['p']=[PAIR[k][IX[k][c]] for k,c in zip(q.k_t33,q.cub_t33)];q=q.sort_values(['k_t33','p','key'],ascending=[True,False,True]);print(len(q),q.groupby(['k_t33','p']).size().to_dict())
w=190;cols=10;n=len(q);sheet=np.full(((n+cols-1)//cols*w,cols*w,3),255,np.uint8)
for m,x in enumerate(q.itertuples()):
    b=organism(f'ext/phylopic/{x.key}.png');f=body(b,2)[0];t=Tree(f);t.prune(TAU*S,1.);im=np.full((*f.shape,3),255,np.uint8);im[f>0]=(200,200,200);nt={u:sum(1 for i in t.inc[u] for v in [t.E[i][0] if t.E[i][1]==u else t.E[i][1]] if t.deg(v)==1) for u in t.inc if t.inc[u]}
    for (u,v,L,P) in t.E.values():
        tip=(t.deg(u)==1)!=(t.deg(v)==1);base=(v if t.deg(u)==1 else u);col=(0,0,200) if tip and nt[base]>=2 else (0,0,0);cv2.polylines(im,[np.round(P[:,:2]).astype(np.int32).reshape(-1,1,2)],False,col,6)
    z=cv2.resize(im,(w-8,w-8),interpolation=cv2.INTER_AREA);cv2.putText(z,f'{x.k_t33}/{x.p} {str(x.name)[:19]}',(2,10),0,.33,(0,0,0),1);r0,c0=m//cols*w,m%cols*w;sheet[r0:r0+w-8,c0:c0+w-8]=z
cv2.imwrite(f'work/{which}.png',sheet);q[['key','name','k_t33','p','set']].to_csv(f'work/{which}.csv',index=False)
