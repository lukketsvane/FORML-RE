"""Line or body: how broad the broadest stretch between two joints is against the limbs, each measured over its middle half, away from the joints. The number is the same however the limbs are strung. For every figure with six to twelve limbs, clear or not. usage: line_body.py part of"""
import sys,os,pickle,json,time;sys.path[:0]=['work']
import numpy as np,pandas as pd,cv2;cv2.setNumThreads(1)
from geom import polys,raster
from skel2 import Tree,body
S=496.;TAU=.033
def mid(P):
    """half breadth over the middle half of a stretch"""
    c=np.r_[0,np.cumsum(np.hypot(np.diff(P[:,0]),np.diff(P[:,1])))];s=np.linspace(.25*c[-1],.75*c[-1],9);return float(np.median(np.interp(s,c,P[:,2])))
def read(im):
    f,m,*_=body(im,2);t=Tree(f);t.prune(TAU*S,1.);lim=[];inn=[];LL=[];LI=[]
    for u,v,L,P in t.E.values():
        if (t.deg(u)==1)!=(t.deg(v)==1):
            Q=P if t.deg(v)==1 else P[::-1];b=u if t.deg(v)==1 else v;c=np.r_[0,np.cumsum(np.hypot(np.diff(Q[:,0]),np.diff(Q[:,1])))];R=min(t.N[b,2],.8*c[-1]);s=np.linspace(R,c[-1],9);lim.append(float(np.median(np.interp(s,c,Q[:,2])[1:7])));LL.append(c[-1]-R)      # a limb, from where it leaves the body
        else: inn.append(mid(P));LI.append(L)
    k=len(lim);return dict(k_=k,limb=float(np.median(lim)),thick=max(lim),body=max(inn),inner=float(np.average(inn,weights=LI)),limblen=float(np.median(LL))/S,shortest=min(LL)/S,innerlen=sum(LI)/S)
if __name__=='__main__':
    a,n=int(sys.argv[1]),int(sys.argv[2]);D=pd.read_parquet('work/D.parquet',columns=['id','i','k_t33','dup','share']);X=pickle.load(open('work/paths.pkl','rb'));I=D[D.k_t33.between(6,12)&~D.dup].i.tolist()[a::n];o=[];t0=time.time();ids=json.load(open('work/ids.json'))
    for i in I:
        try: o.append(dict(i=i,**read(raster([c for s in X[ids[i]][1:] for c in polys(s)],512))))
        except Exception as e: o.append(dict(i=i,err=repr(e)[:90]))
    pd.DataFrame(o).to_pickle(f'work/line_body_{a}.pkl');print(a,len(o),'errors',sum('err' in x for x in o),round(time.time()-t0),'s')
