import sys;sys.path.insert(0,'work')
from data import *
_r=np.random.default_rng(35)
def lim(X,B=2000):
    W=_r.multinomial(len(X),np.ones(len(X))/len(X),size=B);return np.percentile(fitw(W@X)[0],[2.5,97.5])
def bykey(q,key):
    _,i=np.unique(q[key].to_numpy(str),return_inverse=True);X=np.zeros((i.max()+1,NF));np.add.at(X,(i,q.f.to_numpy()),1);return X
