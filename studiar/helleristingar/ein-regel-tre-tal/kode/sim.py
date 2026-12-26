"""The drawings of known form (crowd4), ready for reweighting: what is read, and whether it is clear, given what was drawn."""
import sys;sys.path.insert(0,'work')
from lib import *
KT=range(5,13);OF5={};m=0
for k in KT: OF5[k]=m;m+=len(CODE[k])
NT=m
P5=np.stack([np.concatenate([g[k] for k in KT]) for g in (grow(w) for w in W)])   # chance of each true form given k, for every w on the grid
def sims(path='work/crowd4.pkl'):
    R=pd.DataFrame(pickle.load(open(path,'rb')),columns=['al','k','true','k_t33','cub_t33','c1.0','c1.5','c2.0','maxr','asked']);R=R[R.k.between(5,12)].reset_index(drop=True)
    R['ti']=[OF5[k]+IX[k][c] for k,c in zip(R.k,R.true)];ok=R.k_t33.between(6,12);R['ri']=-1;R.loc[ok,'ri']=idx(R.k_t33[ok],R.cub_t33[ok]);R['in']=ok;R['clear']=ok&(R['c1.0']==R.cub_t33);R['strict']=ok&(R['c1.5']==R.cub_t33);return R
def wi(w): return int(np.argmin(np.abs(L2-np.log2(w))))
def weights(R,w,base=None,pk=None):
    """weight of every drawing so that the drawn forms follow w; base: other weights (thickness); pk: wanted shares of the true numbers of limbs"""
    b=np.ones(len(R)) if base is None else base;n=np.bincount(R.ti,weights=b,minlength=NT);g=P5[wi(w)]
    x=b*g[R.ti]/n[R.ti]
    if pk is None: pk=np.bincount(R.k,minlength=13)/len(R)
    return x*np.asarray(pk)[R.k]
def true_fit(R,x,sel=None):
    s=(R.k>=6).to_numpy()&(np.ones(len(R),bool) if sel is None else sel);i=np.array([OFF[k]+t-OF5[k] for k,t in zip(R.k[s],R.ti[s])]);return fit(i,x[s])
def read_fit(R,x,c='clear'): s=R[c].to_numpy();return fit(R.ri[s].to_numpy(),x[s])
CUT=[0,.035,.05,.065,.08,.1,.13,1]
def thick(R,q):
    """weights that give all drawings with 6 to 12 limbs read the thickness of the kind"""
    a=np.histogram(q,CUT)[0]/len(q);z=R.maxr[R['in']];b=np.histogram(z,CUT)[0]/len(z);r=np.where(b>0,a/np.maximum(b,1e-9),0);return r[np.clip(np.digitize(R.maxr,CUT)-1,0,len(CUT)-2)]
