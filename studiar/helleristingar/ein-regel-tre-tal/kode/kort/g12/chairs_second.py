"""The chairs of six other museums, made before 1925 and since, each number of limbs in a band, and the line of the count. Grey: rows. Pale: more forks than two. Black: on the wrong side of the line.
usage: chairs_second.py file-of-readings folder-of-cut-outs name"""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import cv2,coast
from coast import *
from coasts import panels,told
from weight import vec,best,W as WG,IX
def outline_of(f):
    b=(cv2.imread(f,0)<128).astype(np.uint8);c,_=cv2.findContours(np.pad(b,4),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);c=[np.c_[q[:,0,0],-q[:,0,1]].astype(float) for q in c if len(q)>12];X=np.vstack(c);lo,hi=X.min(0),X.max(0);s=(hi-lo).max();return [(q-(lo+hi)/2)/s for q in c]
def load(pkl,cut):
    d=pd.read_pickle(pkl);d=d[d.k.between(6,12)].copy();d['k']=d.k.astype(int);d['pairs']=[int(PAIR[k][IX[k][x]]) for k,x in zip(d.k,d['cub'])];d['key']=d.museum+'_'+d.id.astype(str)
    for k in d.key: coast._L[k]=outline_of(f'{cut}/{k}.png')
    d['id']=d.key;return d
if __name__=='__main__':
    pkl,cut,name=sys.argv[1:4];d=load(pkl,cut);w=lambda q:float(WG[best(vec(q.rename(columns={'cub':'cub_t33','k':'k_t33'})))])
    a,b=d[~d.new],d[d.new];print(len(a),len(b),round(w(a),2),round(w(b),2));coast.INK=INK
    panels(name,[('Before 1925',a,.72,None,told(a)),('Since 1925',b,.72,None,told(b))],'l',BAND={6:33,7:15,8:11,9:9,10:8,11:7,12:7},GAP=1.,SEP=9.)
