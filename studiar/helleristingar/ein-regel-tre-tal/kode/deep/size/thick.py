"""Large figures given the broad lines of the small ones. For every pair of one kind on one drawing or plate, the larger at least 1.6 times as long: the larger is thickened until its line is as broad, against its length, as in the smaller, and read again."""
import sys;sys.path.insert(0,'deep/size')
from sizes import *
from final import measure,SIZE,TAU
from geom import raster
import cv2,time;cv2.setNumThreads(1)
KAP=1.
def grow(im,r):
    """broader by r pixels on every side (r<0: thinner), then to the usual size"""
    im=np.pad(im,int(abs(r))+4)
    if r>=0: D=cv2.distanceTransform(1-im,cv2.DIST_L2,5);m=(D<=r).astype(np.uint8)
    else: D=cv2.distanceTransform(im,cv2.DIST_L2,5);m=(D>-r).astype(np.uint8)
    return m
def fitbox(m,size):
    y,x=np.nonzero(m);m=m[y.min():y.max()+1,x.min():x.max()+1];s=(size-16)/max(m.shape);q=cv2.resize(m.astype(np.float32),(max(1,round(m.shape[1]*s)),max(1,round(m.shape[0]*s))),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR);o=np.zeros((size,size),np.uint8);a,b=(size-q.shape[0])//2,(size-q.shape[1])//2;o[a:a+q.shape[0],b:b+q.shape[1]]=q>=.5;return o
def read(m): r=measure(m,kappa=KAP);return r['m'][TAU]['k'],r['area']/(r['len']*max(r['box'])**2)
def ras(fid): return raster([p*[1,-1] for p in outline(fid)],SIZE)
