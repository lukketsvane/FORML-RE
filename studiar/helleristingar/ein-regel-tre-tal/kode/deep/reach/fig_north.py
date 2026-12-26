"""What is drawn, on the map of the North. From every square of a hundred kilometres at most MOST figures by lot, no figure on the wrong side of the circle that lies 400 km from Tanum, scraps and letters struck out and boats told from the rest by eye (north_eye.csv), each as near its place as there is room. Black: boats.
python deep/reach/fig_north.py lots: the lots as they were given to the eye; python deep/reach/fig_north.py: the map"""
import json
from lib import *
import matplotlib.pyplot as plt
from matplotlib.path import Path as MP
from matplotlib.patches import PathPatch,Circle
W,H=165,239.;MOST=6;ASK=20;C0=(62.9,19.2);KMM=8.9;HOME=(58.72,11.33);RING=400;NB=['SE','NO','DK','FI']
def P(lon,lat,a=np.radians(C0[0]),b=np.radians(C0[1])):
    """equal areas, centred on the North; kilometres"""
    f,l=np.radians(np.asarray(lat,float)),np.radians(np.asarray(lon,float))-b;k=6371*np.sqrt(2/(1+np.sin(a)*np.sin(f)+np.cos(a)*np.cos(f)*np.cos(l)));return k*np.cos(f)*np.sin(l),k*(np.cos(a)*np.sin(f)-np.sin(a)*np.cos(f)*np.cos(l))
X0,Y0=P(HOME[1],HOME[0]);page_xy=lambda x,y:((np.asarray(x)-X0)/KMM+52,(np.asarray(y)-Y0)/KMM+70)   # a whole page, with Tanum where the whole circle has room
def people():
    e=everything();e=e[e.ok&e.lat.notna()&e.lon.notna()&e.country.isin(NB)].copy();e['m']=e.mclass.str.replace(' ?','',regex=False);e=e[~e.m.isin(['unclassified_motif','scene_composite','cup_mark'])&~e.id.isin(AVOID)]
    e['x'],e['y']=P(e.lon,e.lat);e['sq']=list(zip(np.floor(e.x/100).astype(int),np.floor(e.y/100).astype(int)));return e
def lots():
    e=people();r=np.random.default_rng(11);o=[]
    for s,q in e.sort_values('id').groupby('sq'): o.append(q.iloc[r.permutation(len(q))[:ASK]].assign(turn=lambda x:range(len(x)),of=len(q)))
    return pd.concat(o,ignore_index=True)
def land(ax,color):
    T=json.load(open('ext/atlas50/land-50m.json'));k,o=T['transform']['scale'],T['transform']['translate'];A=[np.cumsum(np.array(a,float),0)*k+o for a in T['arcs']];ring=lambda r:np.vstack([A[a] if a>=0 else A[~a][::-1] for a in r])
    def pol(g): return [p for q in g['geometries'] for p in pol(q)] if g['type']=='GeometryCollection' else ([g['arcs']] if g['type']=='Polygon' else list(g['arcs']))
    for p in pol(T['objects']['land']):
        V,K=[],[]
        for r in p:
            q=ring(r);inside=(q[:,0]>-25)&(q[:,0]<75)&(q[:,1]>38)&(q[:,1]<82)
            if inside.sum()<3: continue
            q=q[inside];x,y=page_xy(*P(q[:,0],q[:,1]))
            if len(q)<4 or x.max()<-20 or x.min()>W+20 or y.max()<-20 or y.min()>H+20: continue
            V+=list(zip(x,y));K+=[MP.MOVETO]+[MP.LINETO]*(len(x)-2)+[MP.CLOSEPOLY]
        if V: ax.add_patch(PathPatch(MP(V,K),facecolor=color,edgecolor='none',zorder=1))
def settle(x,y,w,h,F,inner,hub,R,n=2500,cx=6.4,cy=5.1,gap=.7,lo=6.):
    """each to a cell of a grid, so that all together move as little as can be; then boxes that still touch are pushed off each other and off the fixed boxes F (x, y, w, h), and all are drawn a little to their place"""
    from scipy.optimize import linear_sum_assignment
    gx,gy=np.meshgrid(np.arange(lo+cx/2,W-lo,cx),np.arange(lo+cy/2,H-lo,cy));gx=gx+(np.arange(gx.shape[0])%2)[:,None]*cx/2;C=np.c_[gx.ravel(),gy.ravel()];C=C[C[:,0]<W-lo-cx/3]
    for a,b,u,v in F: C=C[(abs(C[:,0]-a)>(u+cx)/2)|(abs(C[:,1]-b)>(v+cy)/2)]
    t=np.c_[x,y];D=((t[:,None]-C[None])**2).sum(2)+1e5*((np.hypot(*(C-hub).T)<R-2.6)[None]!=inner[:,None])+1e5*(abs(np.hypot(*(C-hub).T)-R)<2.6)[None];a,b=linear_sum_assignment(D);p=C[b[np.argsort(a)]].copy();r=np.random.default_rng(3);p+=r.normal(0,.3,p.shape);q=p.copy();G=np.array(F,float).reshape(-1,4);m=len(p);bw=(np.r_[w,G[:,2]][:,None]+np.r_[w,G[:,2]][None])/2+gap;bh=(np.r_[h,G[:,3]][:,None]+np.r_[h,G[:,3]][None])/2+gap
    for i in range(n):
        z=np.r_[p,G[:,:2]];d=z[:,None]-z[None];ox=bw-abs(d[...,0]);oy=bh-abs(d[...,1]);hit=(ox>0)&(oy>0);np.fill_diagonal(hit,False);u=d/np.maximum(np.hypot(d[...,0],d[...,1]),1e-6)[...,None];v=np.where(hit,np.minimum(ox,oy),0)[...,None];p+=(.35*(u*v).sum(1))[:m]+.012*(1-i/n)*(t-p)+.004*(1-i/n)*(q-p);p[:,0]=np.clip(p[:,0],w/2+lo,W-lo-w/2);p[:,1]=np.clip(p[:,1],h/2+lo,H-lo-h/2);v=p-hub;g=np.hypot(*v.T);far=np.hypot(abs(v[:,0])+w/2,abs(v[:,1])+h/2);near=np.hypot(np.maximum(abs(v[:,0])-w/2,0),np.maximum(abs(v[:,1])-h/2,0));m1=np.where(inner,np.minimum(R-.5-far,0),np.maximum(R+.5-near,0));p+=v/g[:,None]*m1[:,None]
    print('still touching',hit[:m].sum(),'| moved, middle one',round(float(np.median(np.hypot(*(p-t).T)))*KMM),'km, farthest',round(float(np.hypot(*(p-t).T).max())*KMM),'km');return p
if __name__=='__main__':
    also_atlas()
    if 'lots' in sys.argv:
        L=lots();E=pd.read_csv('deep/reach/north_eye.csv');q=L.assign(sq=L.sq.astype(str))[['sq','turn','id']].merge(E,on=['sq','turn'],suffixes=('','_eye'));print('the same lots',len(q)==len(E) and (q.id==q.id_eye).all(),len(E));sys.exit()
    e=people().set_index('id');E=pd.read_csv('deep/reach/north_eye.csv');E=E[(E.eye!='x')&E.id.isin(e.index)];E=E[E.groupby('sq').cumcount()<MOST].reset_index(drop=True);x,y=page_xy(e.x.reindex(E.id).to_numpy(),e.y.reindex(E.id).to_numpy())
    D=km(*HOME,e.lat.reindex(E.id).to_numpy(),e.lon.reindex(E.id).to_numpy());I=D<=RING;print(len(E),'figures,',(E.eye=='b').sum(),'boats,',E.sq.nunique(),'squares | within',RING,'km',(E.eye[I]=='b').sum(),'of',I.sum(),'| beyond',(E.eye[~I]=='b').sum(),'of',(~I).sum())
    B=np.array([np.ptp(np.vstack(outline(i)),0) for i in E.id]);s=np.minimum(5.2/np.sqrt(B[:,0]*B[:,1]),8.4);w,h=B[:,0]*s,B[:,1]*s;hub=np.array(page_xy(*P(HOME[1],HOME[0])));R=RING/KMM
    NAME=[('Tanum',58.72,11.33,-6.6,.2),('Husaby',58.53,13.38,0,-2.9),('Norrköping',58.6,16.1,0,-2.9),('Boglösa',59.6,17.1,7.4,0),('Kivik',55.68,14.23,0,2.9),('Vingen',61.84,5.33,7.0,0),('Nämforsen',63.44,16.86,0,3.),('Alta',69.95,23.2,4.6,0),('Värikallio',65.52,29.3,0,3.)]
    fig=page(W,H);ax=canvas(fig);land(ax,'#ebebeb');F=[]
    for n,la,lo,dx,dy in NAME: a,b=page_xy(*P(lo,la));u=len(n)*1.72+1;ax.add_patch(Circle((a,b),.75,facecolor=INK,edgecolor='white',lw=.5,zorder=6));ax.text(a+dx,b+dy,n,fontsize=9.6,style='italic',ha='center',va='center_baseline',zorder=6);F+=[(a,b,2.,2.),(a+dx,b+dy,u,3.4)]
    F.append((hub[0],hub[1]+R-4.6,34,5.));ax.text(hub[0],hub[1]+R-4.6,'400 km from Tanum',fontsize=9.6,style='italic',ha='center',va='center_baseline',color='#6f6f6f',zorder=6)
    F.append((44,H-46,60,62))                                                             # the sea where the caption stands
    p=settle(x,y,w,h,F,I,hub,R);t=np.linspace(0,2*np.pi,400);ax.plot(hub[0]+R*np.cos(t),hub[1]+R*np.sin(t),color='#8a8a8a',lw=.8,zorder=2)
    k=len(ax.patches)
    for i,r in enumerate(E.itertuples()): soft(ax,r.id,p[i,0],p[i,1],s[i],INK if r.eye=='b' else '#8a8a8a')
    for q in ax.patches[k:]: q.set_edgecolor(q.get_facecolor());q.set_linewidth(.3)                  # or the thinnest lines would not print
    fig.savefig('deep/reach/figs/north.pdf');fig.savefig('deep/reach/figs/north.png',dpi=200)
