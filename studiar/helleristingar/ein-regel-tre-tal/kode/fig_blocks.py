"""Every clear plan with six wings, by what the building is for. With six there are two forms, and the count gives three pairs to one in seven. Grey, a row; black, three pairs. usage: fig_blocks.py seen|sealed [height]"""
import sys;sys.path.insert(0,'work')
from draw import *
import pandas as pd,pickle,cv2
from weight import PAIR,IX
from fig_people import solid
A=sys.argv[1] if len(sys.argv)>1 else 'seen';HM=float(sys.argv[2]) if len(sys.argv)>2 else 168.;q=pd.read_parquet(f'city/houses_{A}.parquet');q=q[q.clear&(q.k_t33==6)].copy();q['p']=[int(PAIR[6][IX[6][c]]) for c in q.cub_t33];XY={}
def outline(c,i):
    if c not in XY: XY[c]={r['id']:np.asarray(r['xy'],float) for r in pickle.load(open(f'city/read/{c}.pkl','rb'))['read']}
    P=XY[c][i];(_,_),(w,h),a=cv2.minAreaRect(P.astype(np.float32));a=np.radians(a if w>=h else a+90);x,y=np.cos(a),np.sin(a);return P@np.array([[x,-y],[y,x]])
J=[(n,q[q.use==u].sample(frac=1,random_state=1)) for u,n in (('terrace','Terraces'),('flats','Flats'),('school','Schools'),('hospital','Hospitals'))];G=6.2
def height(per): return sum(G+141/per*.84*-(-len(z)//per) for _,z in J)
PER=next(p for p in range(12,60) if height(p)<=HM);CW=141/PER;RH=CW*.84;H=height(PER);fig=page(141,H);ax=canvas(fig);y=H
for n,z in J:
    k=int((z.p==3).sum());ax.text(0,y-2.6,n,fontsize=9.2,va='center');ax.text(141,y-2.6,f'{k} of {len(z)}, one in {len(z)/k:.0f}' if k else f'none of {len(z)}',fontsize=9.2,va='center',ha='right',style='italic');y-=5.2
    for i,(c,d,p) in enumerate(zip(z.city,z.id,z.p)):
        P=outline(c,d);lo,hi=P.min(0),P.max(0);s=min(CW*.86/(hi-lo)[0],RH*.84/(hi-lo)[1]);ax.add_patch(PathPatch(solid([(P-(lo+hi)/2)*s+[CW*(i%PER+.5),y-RH*(i//PER+.5)]]),facecolor=INK if p==3 else '#a0a0a0',edgecolor='none'))
    y-=RH*-(-len(z)//PER)+1.
fig.savefig('work/figs/blocks.pdf');fig.savefig('work/figs/blocks.png',dpi=140);print([(n,len(z),int((z.p==3).sum())) for n,z in J],'to a line',PER,'height',round(H,1))
