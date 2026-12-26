"""Heaps of real figures. What every picture of the piles shares: the figures of each kind, turned to stand, and how a heap is set."""
import sys;sys.path[:0]=[p for p in ('work','deep/goats') if p not in sys.path]
import warnings;warnings.filterwarnings('ignore')
import pickle,os
from draw import *
from fig_people import light,solid
from weight import LAW,CODE,PAIR,IX,K,grow
import pandas as pd
from scipy.stats import norm
from scipy.optimize import linear_sum_assignment
OUT='v11/piles/';GROUND='#dcdcdc'
Q=pd.read_pickle('v11/Q.pkl').reset_index(drop=True)
KIND={'people':Q.mclass=='anthropomorph','ships':Q.mclass=='bronze_age_ship','goats':Q.mclass=='caprid','ships cat':Q.catalogue=='bronze_age_ship','goats cat':Q.catalogue=='caprid','painted':Q.technique=='painting'}
SHARE={k:{int(c):float(LAW[k][PAIR[k]==c].sum()) for c in sorted(set(PAIR[k]))} for k in K}      # how common each number of pairs is, by the count
CUM={k:dict(zip(SHARE[k],np.cumsum([0]+list(SHARE[k].values()))[:-1])) for k in K}
def place(k,c):
    """the stretch of the count's order, 0 to 1, that belongs to k limbs with c pairs"""
    a=CUM[k][c];return a,min(1.,a+SHARE[k][c])
# ---- figures, turned to stand
TURN={}
def turns():
    """ships: the hull level and the strokes up; goats: the legs down. From what was read of their limbs before"""
    if TURN: return TURN
    t=pd.read_pickle('deep/ships/tboth.pkl')
    for f,nv in zip(t.id,t.nv):
        if nv is not None and np.ndim(nv)==1 and len(nv)==2 and np.isfinite(nv).all(): TURN[f]=('nv',tuple(nv))
    from face import read
    for f,q in pickle.load(open('deep/goats/limbs.pkl','rb')).items():
        r=read(q)
        if r is not None: TURN.setdefault(f,('down',tuple(r['down'])))
    return TURN
def rot(a): c,s=np.cos(a),np.sin(a);return np.array([[c,-s],[s,c]])
def hull_level(P,least=12):
    """for a ship nobody has read: the long axis is laid level, and the side with more ups and downs is put on top"""
    import cv2
    X=np.vstack(P);lo=X.min(0);M=np.zeros((420,420),np.uint8);cv2.fillPoly(M,[np.round((p-lo)*400+8).astype(np.int32) for p in P],1);y,x=np.nonzero(M);C=np.cov(np.c_[x,y].T);w,v=np.linalg.eigh(C);a=np.arctan2(v[1,1],v[0,1]);a=(a+np.pi/2)%np.pi-np.pi/2
    if abs(a)<np.radians(least): return np.eye(2)
    best=None
    for b in (-a,-a+np.pi):
        q=np.vstack([p@rot(b).T for p in P]);lo=q.min(0);M=np.zeros((620,620),np.uint8);cv2.fillPoly(M,[np.round((p@rot(b).T-lo)*400+8).astype(np.int32) for p in P],1);c=np.nonzero(M.any(0))[0];top=np.array([M[:,i].nonzero()[0].max() for i in c]);bot=np.array([M[:,i].nonzero()[0].min() for i in c]);v=np.abs(np.diff(top)).sum()-np.abs(np.diff(bot)).sum()
        if best is None or v>best[0]: best=(v,b)
    return rot(best[1])
HAND={'manp4-t063-06':45,'syunik70-p134-07':-30,'syunik70-p362-11':220,'manp7-t014-07':-90,'manp6-t056-01':-25,'syunik70-p203-03':25,
      'manp9-t025-14':180,'kyzyl85-p124-22':40,'kyzyl85-p123-05':-105,'syunik70-p322-09':-90,'syunik70-p378-08':-90,'manp6-t059-08':-90,
      'syunik70-p385-04':-25,'norway-onsoy2000-p067-02':180,'shfa-112267-c405':-28,'hr_7db60b6a906d_008':180,'shfa-116921-c409':-26,'hr_64931b86001a_000':-14,
      'hr_45cd4c9e6608_001':-60,'hr_7d53ec4e3e1a_002':-20,'baltzer1911-p086-028':-25,'shfa-122457-c266':180,'hr_90c90736eff5_003':180,'hr_3650f2e8b2ef_000':12,
      'shfa-113217-c52':-16,'hr_1f5c4a1ada59_001':38,'hr_f2dd2985e613_004':-80,'hr_0b35891ffaa9_008':12,'hr_b0a4192eea85_005':45,'hr_32a095e2a715_000':18,
      'hr_3535805d4110_010':45,'hr_17456b230cb2_000':25,'hr_269194b77a81_000':50,'hr_4fa683abdbf1_000':-42,'hr_5485d9d5d2e4_002':-25,'hr_787e4a9b6fba_003':-45,
      'hr_893c7cf6c970_005':180,'hr_b1965acd063b_003':180,'hr_d6edc83b6a35_004':27,'hr_da99c107880a_000':-10,'shfa-114380-c23':-35,'holmberg1848-p219-25':36,
      'shfa-122457-c307':190,'baltzer1911-p064-066':38,'baltzer1911-p082-040':-45,'baltzer1911-p086-029':-60,'unimus-um-13120902-c92':12,'aspeberget-moyano-52325a0618':-38,
      'aspeberget-moyano-b41aad28f5':10,'shfa-122263-c69':15,'hr_92247fa49d13_004':22}   # turned further by eye, degrees against the clock, on top of the turn read by the program
SHAPES={};CACHE=OUT+'_shapes.pkl'
if os.path.exists(CACHE): SHAPES=pickle.load(open(CACHE,'rb'))
def shape(f,kind='',tol=.004):
    """the filled silhouette: polygons with the foot at y=0, the middle at x=0, longest side 1; and its breadth and height"""
    key=(f,kind[:4],tol)+((HAND[f],) if kind and f in HAND else ())
    if key in SHAPES: return SHAPES[key]
    P=light(f,tol,.0002);t=turns().get(f) if kind else None;R=np.eye(2)
    if kind.startswith('ship'):
        if t and t[0]=='nv': a,b=t[1];R=np.array([[b,-a],[a,b]])
        else: R=hull_level(P)
    elif t and kind.startswith('goat') and t[0]=='down':
        a=np.arctan2(-t[1][1],t[1][0])+np.pi/2;a=(a+np.pi)%(2*np.pi)-np.pi                        # the picture's y runs down, ours up
        if abs(a)>np.radians(12): R=rot(-a)
    if kind and f in HAND: R=rot(np.radians(HAND[f]))@R
    P=[p@R.T for p in P];X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=(hi-lo).max();P=[(p-[(lo[0]+hi[0])/2,lo[1]])/s for p in P];SHAPES[key]=(P,(hi-lo)[0]/s,(hi-lo)[1]/s);return SHAPES[key]
def keep(): pickle.dump(SHAPES,open(CACHE,'wb'))
def put(ax,S,x,y,s,color=INK,z=3,ec='none',lw=0): ax.add_patch(PathPatch(solid([p*s+[x,y] for p in S[0]]),facecolor=color,edgecolor=ec,lw=lw,zorder=z))
# ---- a heap, set in lines like type
def largest(v,n):
    """whole numbers that add up to n, as near v as can be"""
    v=np.asarray(v,float);f=np.floor(v).astype(int);r=n-f.sum();o=np.argsort(-(v-f))
    if r>0: f[o[:r]]+=1
    elif r<0:
        for j in np.argsort(v-f):
            if r==0: break
            if f[j]>0: f[j]-=1;r+=1
    return f
def lines(gx,H,n,rh):
    """the heap under the height H over the points gx, cut in lines rh high: for every line its stretches (left, right, foot, how many figures)"""
    A=np.trapezoid(H,gx);a=A/n;dx=gx[1]-gx[0];S=[];j=0
    while (j+.5)*rh<H.max():
        on=H>=(j+.5)*rh;e=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]));S+=[(gx[u]-dx/2,gx[v-1]+dx/2,j*rh) for u,v in zip(e[::2],e[1::2])];j+=1
    m=largest([(r-l)*rh/a*n/sum((R-L)*rh/a for L,R,_ in S) for l,r,_ in S],n);return [(l,r,y,int(c)) for (l,r,y),c in zip(S,m) if c>0]
def seat(L,lo,hi,w,rng,rounds=40000):
    """who goes where: every figure in a seat within its own stretch lo..hi, and the lines equally full of breadth w"""
    X=np.concatenate([l+(np.arange(m)+.5)*(r-l)/m for l,r,_,m in L]);ln=np.concatenate([[i]*m for i,(_,_,_,m) in enumerate(L)]);n=len(X);assert n==len(lo)
    D=np.maximum(0,np.maximum(lo[:,None]-X[None],X[None]-hi[:,None]));C=D**2+rng.uniform(0,.02,(n,n));a,b=linear_sum_assignment(C);s=np.empty(n,int);s[b]=a      # s[seat]=figure
    miss=D[a,b];LEN=np.array([r-l for l,r,_,_ in L]);W=np.array([w[s[ln==i]].sum() for i in range(len(L))]);T=LEN*W.sum()/LEN.sum()
    for _ in range(rounds):
        p,q=rng.integers(0,n,2);i,j=ln[p],ln[q]
        if i==j: continue
        f,g=s[p],s[q]
        if D[f,q]>D[f,p]+.3 or D[g,p]>D[g,q]+.3: continue
        d=w[g]-w[f];old=((W[i]-T[i])/LEN[i]**.5)**2+((W[j]-T[j])/LEN[j]**.5)**2;new=((W[i]+d-T[i])/LEN[i]**.5)**2+((W[j]-d-T[j])/LEN[j]**.5)**2
        if new<old: s[p],s[q]=g,f;W[i]+=d;W[j]-=d
    return s,ln,miss
def set_heap(ax,L,s,ln,F,x0,y0,rh,color=INK,fill=.95,gap=.35,most=1.25):
    """draw the lines: every figure as high as the line, those too broad made smaller, the rest of the line shared out as space"""
    k=0;size=[]
    for i,(l,r,y,m) in enumerate(L):
        f=[F[j] for j in s[ln==i]];w=np.array([S[1]/S[2] for S in f])*rh*fill;h=np.ones(m)*rh*fill;mean=(r-l)/m;big=w>1.9*mean;h[big]*=1.9*mean/w[big];w[big]=1.9*mean
        room=(r-l)-gap*m;c=min(1.,room/w.sum())
        # those that are broad give way first
        w,h=w*c,h*c;g=((r-l)-w.sum())/m;x=l+g/2
        for S,a,b in zip(f,w,h): put(ax,S,x0+x+a/2,y0+y,b/S[2],color);x+=a+g;size.append(b)
    return size
