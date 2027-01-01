"""one goat, one line of measures: its legs, horns and tail, each on its own, in shares of the back (hindmost leg to horn); all heads to the right"""
from g import *
from face import read,start
import pickle
_L=None
def lines():
    global _L
    if _L is None: _L=pickle.load(open('deep/goats/limbs.pkl','rb'))
    return _L
def resample(X,n):
    X=np.asarray(X,float)[:,:2];s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];t=np.linspace(0,s[-1],n);return np.c_[np.interp(t,s,X[:,0]),np.interp(t,s,X[:,1])]
def frame(q,margin=.3):
    """the limbs in the goat's own frame: x to the front, y up, hindmost leg at 0,0 and the foot of the horn at 1 along the back"""
    r=read(q)
    if r is None or r['side']==0 or r['margin']<margin or len(r['legs'])<2: return None
    a=r['right']*r['side'];up=-r['down'];M=np.c_[a,up];leg=sorted(r['legs'],key=lambda j:q[j][4][0,:2]@a);o=q[leg[0]][4][0,:2].astype(float);h=q[r['horn']][4][0,:2]-o;b=np.hypot(*h)
    if b<.08: return None
    c,s=(h@M)/b;R=np.array([[c,-s],[s,c]])   # turn the back level
    Y=[(np.c_[l[4][:,:2]-o]@M@R)/b for l in q];return Y,leg,r['horn'],b,r
def ang(v): return np.arctan2(v[1],v[0])
def measures(q):
    f=frame(q)
    if f is None: return None
    Y,leg,h,b,r=f
    if len(leg)>4: extra=len(leg)-4
    p=np.array([np.hypot(*np.diff(y,axis=0).T).sum() for y in Y]);H=resample(Y[h],9);d=np.diff(H,axis=0);t=np.unwrap(np.arctan2(d[:,1],d[:,0]));ch=np.hypot(*(H[-1]-H[0]))/max(p[h],1e-6)
    s=np.array([Y[j][0,0] for j in leg]);l=p[leg];st=np.array([ang(start(Y[j])) for j in leg]);ga=np.diff(np.sort(s));rest=[j for j in range(len(Y)) if j not in leg and j!=h];tail=[j for j in rest if Y[j][0,0]<.35];horns=1+sum((Y[j][-1,1]-Y[j][0,1]>.15) and p[j]>.4*p[h] and Y[j][0,0]>.6 for j in rest)
    T=resample(Y[tail[0]],3) if tail else None
    return dict(horn=np.log(p[h]),horn_dir=np.cos(t[0]),horn_dir2=np.sin(t[0]),horn_turn=t[-1]-t[0],horn_chord=ch,horn_tipx=H[-1,0],horn_tipy=H[-1,1],horn_top=H[:,1].max(),
      leg=np.log(l.mean()),leg_var=l.std()/l.mean(),leg_lean=st.mean() if np.ptp(st)<4 else -1.57,leg_fan=np.std(st),leg_last=s.max(),leg_gap=ga.max()/max(np.ptp(s),1e-3),leg_gapmin=ga.min()/max(np.ptp(s),1e-3),leg_front=ang(start(Y[leg[-1]]))%(2*np.pi),
      tail=float(p[tail[0]]) if tail else 0.,tail_x=float(T[-1,0]) if tail else 0.,tail_y=float(T[-1,1]) if tail else 0.,
      n_legs=len(leg),n_horns=horns,n_tail=len(tail),back=b,side=r['side'],margin=r['margin'],tilt=np.degrees(np.arctan2(r['down'][0],r['down'][1])))
HORN=['horn','horn_dir','horn_dir2','horn_turn','horn_chord','horn_tipx','horn_tipy','horn_top'];LEG=['leg','leg_var','leg_lean','leg_fan','leg_last','leg_gap','leg_gapmin','leg_front'];TAIL=['tail','tail_x','tail_y']
def table(half,classes=('caprid',),kmin=5,kmax=12):
    d=herd(half,classes);L=lines();d=d[d.id.isin(L)&d.k.between(kmin,kmax)];M={f:measures(L[f]) for f in d.id};d=d[[M[f] is not None for f in d.id]];return pd.concat([d.reset_index(drop=True),pd.DataFrame([M[f] for f in d.id])],axis=1)
def tidy(t):
    """keeps the goats whose horn can be trusted: it leaves the back upward, rises at least a quarter of the back above it, is a third of the back long or more, stands beyond the legs, and the legs hang from the back"""
    return t[(t.margin>.4)&(t.horn>-1.2)&(t.horn_dir2>.2)&(t.horn_top>.25)&(t.ly<.35)]
def foot(q):
    f=frame(q);Y,leg=f[0],f[1];return max(abs(Y[j][0,1]) for j in leg)
