"""A photograph of one chair to a black shape: ISNet (general use) says what stands in front, and whatever is not joined to the edge of the photograph is chair, as with the first 1,905 chairs. Nothing is read here."""
import sys,os;import numpy as np,cv2;cv2.setNumThreads(1)
import onnxruntime as ort
M='ext/museum/model/isnet.onnx';_S={}
def net(threads=2):
    if 'n' not in _S: o=ort.SessionOptions();o.intra_op_num_threads=threads;o.inter_op_num_threads=1;_S['n']=ort.InferenceSession(M,o,providers=['CPUExecutionProvider'])
    return _S['n']
def front(im,threads=2):
    """share of front for every pixel, 0 to 1"""
    h,w=im.shape[:2];x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA if max(h,w)>1024 else cv2.INTER_LINEAR)[...,::-1].astype(np.float32);x=x/max(x.max(),1e-6)-.5;n=net(threads);y=n.run(None,{n.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];y=(y-y.min())/max(y.max()-y.min(),1e-9);return cv2.resize(y,(w,h),interpolation=cv2.INTER_LINEAR)
def shape(p):
    """the largest piece with its holes filled, its share of all that is in front, how much of the edge of the photograph it covers, and how much of it the net is in doubt about"""
    w=(p<.5).astype(np.uint8);q=np.pad(w,1,constant_values=1);n,l=cv2.connectedComponents(q,connectivity=4);m=(l!=l[0,0])[1:-1,1:-1].astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8));n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    if n<2: return None
    a=s[1:,4];b=l==1+int(a.argmax());return b,float(a.max()/a.sum()),float(np.r_[b[0],b[-1],b[:,0],b[:,-1]].mean()),float(((p>.15)&(p<.85)).sum()/max(1,b.sum()))
