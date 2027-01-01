"""Every clear plan with six to twelve wings in the 54 cities, over an opening, by the number of wings, turned level. Grey, all wings on one line; black, the others. As fig_ends.py has the figures from rock."""
import sys;sys.path.insert(0,'work')
import pickle,cv2
from draw import *
import pandas as pd
from fig_people import solid
from weight import PAIR,IX
W,H=150.,212.3;q=pd.concat([pd.read_parquet(f'city/houses_{a}.parquet') for a in ('seen','sealed')],ignore_index=True);q=q[q.clear].copy();q['row']=[int(PAIR[int(k)][IX[int(k)][c]]==2) for k,c in zip(q.k_t33,q.cub_t33)]
XY={}
for c,g in q.groupby('city'):
    keep=set(g.id)
    for r in pickle.load(open(f'city/read/{c}.pkl','rb'))['read']:
        if r['id'] in keep:
            P=np.asarray(r['xy'],float);(_,_),(w,h),a=cv2.minAreaRect(P.astype(np.float32));a=np.radians(a if w>=h else a+90);x,y=np.cos(a),np.sin(a);XY[c,r['id']]=P@np.array([[x,-y],[y,x]])
q=q.sample(frac=1,random_state=2).sort_values(['k_t33','row'],ascending=[True,False],kind='stable');NX=24;NY=-(-len(q)//(2*NX));px,py=W/NX,H/NY;F=[page(W,H) for _ in range(2)];A=[canvas(f) for f in F]
for i,f in enumerate(q.itertuples()):
    p,j=divmod(i,NX*NY);P=XY[f.city,f.id];lo,hi=P.min(0),P.max(0);s=min(px*.88/(hi-lo)[0],py*.86/(hi-lo)[1]);A[p].add_patch(PathPatch(solid([(P-(lo+hi)/2)*s+[(j%NX+.5)*px,H-(j//NX+.5)*py]]),facecolor='#a6a6a6' if f.row else INK,edgecolor='none'))
A[1].text(W-.4,H/NY*.5,'Every clear plan in 54 cities, 1\u2009639 in all. Grey: rows. © OpenStreetMap contributors.',fontsize=8.8,ha='right',va='center')
for p in (0,1): F[p].savefig(f'work/figs/town{p+1}.pdf');F[p].savefig(f'work/figs/town{p+1}.png',dpi=110)
print(len(q),'plans, on one line',int(q.row.sum()),'cells',NX,NY,2*NX*NY,q.groupby('k_t33').row.agg(['size','sum']).to_dict())
