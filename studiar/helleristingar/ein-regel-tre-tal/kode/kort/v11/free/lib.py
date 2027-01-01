"""what the free trials share: which figure stands for which form, smooth outlines, and the constellation of a figure"""
import sys;sys.path[:0]=['v11/free','work']
import numpy as np,pandas as pd,cv2
from scipy.ndimage import gaussian_filter1d as _g
from draw import *
from fig_people import light,solid
from axis import tree_of
from weight import CODE,PAIR,IX,LAW
PICK={(4,0):4726,(5,0):67530,(6,0):61705,(6,1):75058,(7,0):86302,(7,1):52815,(8,0):4990,(8,1):77793,(8,2):80933,(8,3):96076,
 (9,0):86503,(9,1):4905,(9,2):87050,(9,3):28918,(9,4):82923,(9,5):49072,
 (10,0):62205,(10,1):74079,(10,2):90974,(10,3):74182,(10,4):82760,(10,5):53010,(10,6):63667,(10,7):67954,(10,8):88744,(10,9):30312,(10,10):67595,
 (11,0):35013,(11,1):30990,(11,2):40533,(11,3):33004,(11,4):86954,(11,5):4191,(11,6):5032,(11,7):3161,(11,8):76439,(11,9):42182,(11,10):39445,(11,11):5157,(11,12):51278,(11,13):79553,(11,14):55871,(11,15):91257,(11,16):54901,(11,17):80993,
 (12,0):71886,(12,1):73605,(12,2):90486,(12,3):44850,(12,4):28265,(12,5):88082,(12,6):82709,(12,7):52911,(12,8):1751,(12,9):97295,(12,10):59051,(12,11):45856,(12,12):64068,(12,13):49921,(12,14):68190,(12,15):25944,(12,16):52672,(12,17):42134,(12,18):44103,(12,19):56432,(12,20):74820,(12,21):64429,(12,22):3617,(12,23):33247,(12,24):4541,(12,25):1334,(12,26):54181,(12,27):36067,(12,28):56638,(12,29):71432,(12,30):51262,(12,31):44071,(12,32):52608,(12,33):96136,(12,34):74696,(12,35):54293}
# the choice for the sky and the shell: where the only clear figure is a ruin, a better kept one with a joint in doubt
SHOW=dict(PICK);SHOW.update({(10,3):77406,(12,32):1042,(12,17):40495,(11,9):1044,(11,16):39549,(12,20):25612,(10,8):69082,(10,10):59077,(12,6):70990})
_D=None
def table():
    global _D
    if _D is None: _D=pd.read_parquet('work/D.parquet').set_index('i')
    return _D
def check():
    """every figure has the form it stands for; clear where a clear one exists"""
    from base import usable
    D=table();U=D[usable(D)&~D.dup];C=U[U['c1.0']==U.cub_t33];have=set(zip(C.k_t33.astype(int),C.cub_t33));n=[0,0]
    for (k,j),i in PICK.items():
        r=D.loc[i];c=CODE[k][j];assert int(r.k_t33)==k and r.cub_t33==c,(k,j,i,int(r.k_t33));clear=r['c1.0']==c;assert clear or (k,c) not in have,('a clear one exists',k,j,i);assert i in U.index,('not usable or a double',k,j,i);n[clear]+=1
    assert len(PICK)==81;return dict(clear=n[1],doubt=n[0])
def clear(i): r=table().loc[i];return r['c1.0']==r.cub_t33
def smooth(fid,f=5.,main=False):
    """the outline without the steps of a pixel; main: only what hangs together with the figure"""
    O=outline(fid);L=[np.abs(np.diff(np.vstack([p,p[:1]]),axis=0)) for p in O];e=np.vstack(L);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];flat=e.min(1)<1e-3*l;P=O
    if l[flat].sum()/l.sum()>=.6:
        px=np.percentile(l[flat],10);P=[]
        for p in O:
            q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
            if s[-1]<9*px: continue
            t=np.arange(0,s[-1],px/4);P.append(np.c_[[_g(np.interp(t,s,q[:,i]),f,mode='wrap') for i in (0,1)]].T)
    if main and len(P)>1:
        big=max(P,key=lambda p:abs(area(p)));b=Path(big);P=[p for p in P if p is big or b.contains_point(p.mean(0)) or np.hypot(*(p[:,None,::4]-0 if False else (p[:,None]-big[None,::3])).reshape(-1,2).T).min()<.012]
    return P
def frame(P):
    X=np.vstack(P);lo,hi=X.min(0),X.max(0);return (lo+hi)/2,hi-lo
def cells(fid):
    """the constellation: tips, joints and the lines between them, as nodes and edges"""
    E,t,j=tree_of(fid);N={};A={}
    for u,v,p,_ in E: N[u],N[v]=p[0],p[-1];A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    return {u:(N[u],len(A[u])==1) for u in N},[(u,v,p) for u,v,p,_ in E]
def dp(p,tol): return cv2.approxPolyDP((p*8192).astype(np.int32)[:,None],tol*8192,False)[:,0]/8192.
def body(i):
    """the figure as drawn in the sky and the shell; one tracing has crumbs beside the figure, they are left out"""
    P=melt(table().id[i])
    if i==44850: b=max(P,key=lambda p:abs(area(p)));q=Path(b);P=[p for p in P if p is b or q.contains_point(p.mean(0))]
    return P
if __name__=='__main__': print(check())
def grid(fid):
    """the step of the tracing's pixels, as a share of the figure's longest side; 0 where the outline was drawn by hand"""
    e=np.vstack([np.diff(np.vstack([p,p[:1]]),axis=0) for p in outline(fid)]);l=np.hypot(*e.T);k=l>1e-9;e,l=e[k],l[k];a=np.degrees(np.arctan2(e[:,1],e[:,0]))%45;g=np.minimum(a,45-a)<.6
    return float(np.percentile(l[g],10)) if l[g].sum()/l.sum()>=.6 else 0.
def melt(fid,f=.85,N=1500,least=.0022,cut_=.46,hole=.0004):
    """the figure without the steps of the tracing: laid out large, blurred by less than a pixel of the tracing, and cut out again; specks of lost paint are closed"""
    px=grid(fid);S=N*.92;im=np.zeros((N,N),np.uint8);cv2.fillPoly(im,[np.round((p*S+N/2)*16).astype(np.int32) for p in outline(fid)],255,cv2.LINE_8,4);s=max(min(px,.03)*f,least)*S;b=cv2.GaussianBlur(im.astype(np.float32),(0,0),s);m=(b>cut_*255).astype(np.uint8)
    o=[];C,T=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for c,t in zip(C,T[0]):
        if len(c)<12 or (t[3]>=0 and cv2.contourArea(c)<hole*S*S): continue
        q=cv2.approxPolyDP(c,.45,True)[:,0].astype(float)
        if len(q)>2: o.append((q-N/2)/S)
    return o or outline(fid)
