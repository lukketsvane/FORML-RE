"""Final measurement of one figure at 512 px."""
import sys;sys.path.insert(0,'work')
import numpy as np,cv2;cv2.setNumThreads(1)
from skel2 import Tree,body,EL
from form2 import plain,axis_limbs
from form import canon,depth
from geom import polys,raster
SIZE=512;S=496.;TAU=.033;TAUS=(.02,.033,.05,.075);LAMS=(.5,1.,1.5)
def types(t,lam,tau):
    p=plain(t.adj(t.joints(lam,max(4.,.6*tau*S))));k=sum(len(v)==1 for v in p.values());return k,(canon(p) if k else '.')
def limbs(t,of,n=12):
    out=[]
    for i,(u,v,L,P) in t.E.items():
        q=t.limb(i)
        if q is None: continue
        p,w,tip,b=q;Q=P if u==b else P[::-1];c=np.r_[0,np.cumsum(np.hypot(np.diff(Q[:,0]),np.diff(Q[:,1])))];R=t.N[b,2];s=np.linspace(min(R,c[-1]),c[-1],n)
        X=np.c_[np.interp(s,c,Q[:,0]),np.interp(s,c,Q[:,1]),np.interp(s,c,Q[:,2])]/S;out.append(dict(tip=int(tip),base=int(b),joint=int(of.get(b,b)),p=round(p/S,4),w=round(w/S,4),R=round(R/S,4),X=X.astype(np.float32)))
    return out
def measure(im,kappa=1.,close=2,lims=True):
    f,m,share,parts,holes,_=body(im,close);r=dict(share=float(share),parts=parts,holes=holes,ink=int(m.sum()),area=int(f.sum()))
    c=max(cv2.findContours(f,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);r['hull']=float(cv2.contourArea(cv2.convexHull(c)));r['per']=float(cv2.arcLength(c,True))
    o=cv2.morphologyEx(cv2.morphologyEx(np.pad(f,8),cv2.MORPH_CLOSE,EL(4)),cv2.MORPH_OPEN,EL(3));cc=cv2.findContours(o,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];r['rough']=r['per']/max(1.,max((cv2.arcLength(x,True) for x in cc),default=1.))
    ys,xs=np.nonzero(f);y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max();H=y1-y0+1;W=x1-x0+1;r['box']=(int(W),int(H));r['flat']=float(max(f[y0].sum()/W,f[y1].sum()/W,f[:,x0].sum()/H,f[:,x1].sum()/H))
    t=Tree(f);r['m']={}
    for tau in TAUS:
        t.prune(tau*S,kappa);b=plain(t.adj());k=sum(len(v)==1 for v in b.values());r['m'][tau]=dict(k=k,raw=canon(b) if k else '.',rd=depth(b) if k else 0,**{f'l{l}':types(t,l,tau)[1] for l in (LAMS if tau==TAU else (1.,))})
        ks=[u for u in t.inc if t.inc[u]];r['m'][tau]['N']=np.array([[u,*t.N[u]] for u in ks],np.float32);r['m'][tau]['E']=np.array([[e[0],e[1],e[2]] for e in t.E.values()],np.float32)
        if tau==TAU:
            C0=c[:,0,:].astype(float);tp=[u for u in ks if t.deg(u)==1];r['ord']=[u for _,u in sorted((int(np.argmin(((C0-t.N[u,:2])**2).sum(1))),u) for u in tp)]
            of=t.joints(1.,max(4.,.6*tau*S));r['maxr']=float(max([t.N[u,2] for u in t.inc if t.inc[u]],default=(f.sum()/np.pi)**.5))/S;r['len']=float(sum(e[2] for e in t.E.values()))/S
            if k>=2 and lims:
                x=axis_limbs(t.adj(),t.N,c[:,0,:].astype(float));L=limbs(t,of);A={}
                if x:
                    r['axis']=x[0]/S;r['ends']=(int(x[1]),int(x[2]));r['al']=[(a,s_,l,n,int(u),int(of.get(u,u)),tt) for a,s_,l,n,u,tt in x[3]]
                r['L']=L
    return r
if __name__=='__main__':
    import pickle,json
    a,n=int(sys.argv[1]),int(sys.argv[2]);lim=int(sys.argv[3]) if len(sys.argv)>3 else None
    X=pickle.load(open('work/paths.pkl','rb'));ids=json.load(open('work/ids.json'));out=[];err=0;I=list(range(a,len(ids),n))[:lim]
    for q,i in enumerate(I):
        try:
            Q=[c for s in X[ids[i]][1:] for c in polys(s)];r=measure(raster(Q,SIZE));d=np.vstack([np.diff(q,axis=0) for q in Q if len(q)>1]);l=np.hypot(d[:,0],d[:,1]);h=(np.abs(d).min(1)<1e-6*max(l.max(),1e-9))&(l>0);w=max(np.ptp(np.vstack(Q),0));r['hv']=float(l[h].sum()/l.sum());r['step']=float(np.median(l[h])/w) if h.any() else 0.;r['nseg']=int((l>0).sum())
        except Exception as e: r=dict(err=repr(e));err+=1
        r['i']=i;out.append(r)
        if (q+1)%2500==0: print(a,q+1,err,flush=True)
    pickle.dump(out,open(f'work/g/{a}.pkl' if lim is None else f'work/g/test{a}.pkl','wb'));print('done',a,len(out),'err',err,flush=True)
