"""Does a broad body make forks by itself, in the program's eye? Take the clear figures that are drawn as a line (body no more than 1.6 times as broad as the limbs), keep every limb as it is and where it is, make the body broader and broader, and read them again. usage: stroke_fat.py part of, for part 0 to 3 of 4; then stroke_fat.py read"""
import sys,pickle,json,time;ARG=sys.argv[1:];sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from stroke_plate import measured,Q
import cv2;cv2.setNumThreads(1)
from geom import polys,raster
from skel2 import Tree,body
from final import types,TAU,S as SIDE
F=(1.,2.,3.,4.5,6.,8.)
def draw(edges,scale):
    """edges: lists of x,y,r. Scaled so that the longer side is S, as every figure is."""
    P=np.vstack(edges);lo=(P[:,:2]-P[:,2:]).min(0);hi=(P[:,:2]+P[:,2:]).max(0);f=SIDE/max(hi-lo);im=np.zeros((528,528),np.uint8)
    for e in edges:
        c=np.r_[0,np.cumsum(np.hypot(*np.diff(e[:,:2],axis=0).T))]*f;m=max(2,int(c[-1]/1.5));s=np.linspace(0,c[-1],m);x=np.c_[[np.interp(s,c,e[:,j]*f) for j in range(3)]].T
        for u,v,r in x: cv2.circle(im,(int(round((u-lo[0]*f+16)*16/1.)) if 0 else int(round(u-lo[0]*f+16)),int(round(v-lo[1]*f+16))),max(1,int(round(r))),1,-1)
    return im
def fatten(a,n):
    E=measured(Q);E=E[E.B<=1.6].reset_index(drop=True);q=E.iloc[a::n];X=pickle.load(open('work/paths.pkl','rb'));o=[];t0=time.time()
    for w in q.itertuples():
        f,m,*_=body(raster([c for s in X[w.id][1:] for c in polys(s)],512),2);t=Tree(f);t.prune(TAU*SIDE,1.);lim=[];inn=[]
        for u,v,L,P in t.E.values():
            if (t.deg(u)==1)!=(t.deg(v)==1): lim.append((P if t.deg(v)==1 else P[::-1],u if t.deg(v)==1 else v))
            else: inn.append(P)
        R0=np.median([np.median(p[len(p)//4:max(len(p)//4+1,3*len(p)//4),2]) for p,_ in lim]);r=dict(id=w.id,true=w.cub_t33,k=w.k)
        for g in F:
            new=[np.c_[p[:,:2],np.full(len(p),g*R0)] for p in inn];d=max(0.,(g-1)*R0)
            for p,b in lim:                                      # the limb is moved out by as much as the body has grown, so that as much of it sticks out as before
                z=p[min(len(p)-1,max(3,int(2*p[0,2])))]-p[0];h=np.hypot(z[0],z[1]);z=z[:2]/max(h,1e-6);y=p.copy();y[:,:2]+=z*d;y[:,2]=np.minimum(y[:,2],1.4*R0);new.append(np.vstack([np.r_[p[0,:2],R0][None],y]))
            try:
                im=draw(new,1.);f2,*_=body(im,2);u=Tree(f2);u.prune(TAU*SIDE,1.);k1,c1=types(u,1.,TAU);k0,c0=types(u,0.,TAU);r[g]=(k0,c0,c1)
            except Exception as e: r[g]=(0,'.',repr(e)[:40])
        o.append(r)
    pickle.dump(o,open(f'work/stroke_fat_{a}.pkl','wb'));print(a,len(o),'of',len(q),round(time.time()-t0))
def read():
    R=pd.DataFrame(sum((pickle.load(open(f'work/stroke_fat_{a}.pkl','rb')) for a in range(4)),[]));row=lambda k,c:PAIR[k][IX[k][c]]==2;R['row']=[row(k,c) for k,c in zip(R.k,R.true)];print(len(R),'figures, rows as drawn on rock',R.row.mean().round(3))
    for g in F:
        x=pd.DataFrame(R[g].tolist(),columns=['k_t33','cub_t33','other'],index=R.index);ok=x.k_t33.between(6,12)&np.array([c in IX.get(int(k),{}) for k,c in zip(x.k_t33,x.cub_t33)]);cl=ok&(x.cub_t33==x.other);y=x[cl];rw=np.array([row(k,c) for k,c in zip(y.k_t33,y.cub_t33)]);b=R.row[y.index].values
        print(f"body {g:3.1f} times the limbs: {ok.sum():5d} read with 6 to 12 limbs, {cl.sum():5d} clear | held, clear {100*fits(vec(y))['held']:3.0f}, with a joint in doubt {100*fits(vec(x[ok&~cl]))['held'] if (ok&~cl).sum()>20 else float('nan'):3.0f} | rows read as rows {rw[b].mean():.3f}, others read as rows {rw[~b].mean():.3f}")
if __name__=='__main__': read() if ARG==['read'] else fatten(int(ARG[0]),int(ARG[1]))
