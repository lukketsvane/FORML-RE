"""How many limbs ago was the neighbour drawn? Chance that the new limb lands beside (or on) the limb drawn n limbs earlier, against equal chance."""
import sys;sys.path.insert(0,'work')
from choice import *
def lags(H,top=5):
    r=[]
    for n in range(top):
        g=H[H.lag.map(len)>n];b=np.array([l[n][0] for l in g.lag]);o=np.array([l[n][1] for l in g.lag]);k=g.k.to_numpy(float);r.append(dict(ago=n+1,n=len(g),beside=b.mean(),chance=(2/(2*k-3)).mean(),on=o.mean(),chance_on=(1/(2*k-3)).mean()))
    return pd.DataFrame(r)
if __name__=='__main__':
    H=pd.read_pickle(sys.argv[1]);H=H[H.k>=4].reset_index(drop=True);T=lags(H);T['times']=T.beside/T.chance;T['times_on']=T.on/T.chance_on;print(T.round(3).to_string());q=H[H.lag.map(len)>=3].reset_index(drop=True);print('same steps, three lags known, n',len(q));T=lags(q,3);T['times']=T.beside/T.chance;T['times_on']=T.on/T.chance_on;print(T.round(3).to_string())
