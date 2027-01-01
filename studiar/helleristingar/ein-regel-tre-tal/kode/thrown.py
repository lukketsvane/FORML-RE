"""As many figures as there are clear ones on rock, with as many limbs each, thrown by the rule: the history by lot first, then a drawing that fits it. For the back end sheets."""
import sys,pickle,time;sys.path.insert(0,'work')
from throw import *
from base import pd,usable
from weight import PAIR,IX
from multiprocessing import Pool
D=pd.read_parquet('work/D.parquet',columns=None);K=np.sort(D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)].k_t33.values.astype(int))
def one(i):
    k=int(K[i]);g=throw(k,100000+i)
    if g is None: return (k,None,None)
    return (k,int(PAIR[k][IX[k][code(g)]]),[C[::3].astype('float32') if len(C)>9 else C.astype('float32') for C,_,_ in g.E])
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);t0=time.time();I=list(range(a,len(K),b))
    with Pool(1) as p: R=p.map(one,I,chunksize=20)
    pickle.dump(R,open(f'work/thrown_{a}.pkl','wb'));print(a,len(R),'not drawn',sum(r[1] is None for r in R),round(time.time()-t0),'s')
