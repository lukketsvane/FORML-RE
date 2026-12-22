"""What was drawn, behind what is read: every group is matched with simulated drawings of the same thickness and the same number of limbs."""
import sys,json,pickle;sys.path.insert(0,'work')
from base import *;from openjoints3 import rows
from joblib import Parallel,delayed
CUT=[0,.035,.05,.065,.08,.1,.13,1]
R=pd.DataFrame(pickle.load(open('work/crowd4.pkl','rb')),columns=['al','k','true','k_t33','cub_t33','c1.0','c1.5','c2.0','maxr','asked']);R['b']=pd.cut(R.maxr,CUT,labels=False)
def wt(q,z):
    """weights on simulated drawings z that give them the group's thickness and limb numbers"""
    a=q.groupby([q.k_t33.clip(upper=11),'b']).size();b=z.groupby([z.k_t33.clip(upper=11),'b']).size();w=(a/b).replace(np.inf,0).fillna(0);return np.array([w.get((min(k,11),c),0.) for k,c in zip(z.k_t33,z.b)])
def group(name,q):
    q=q[q.k_t33.between(6,12)].copy();q['b']=pd.cut(q.maxr,CUT,labels=False);o={}
    for how,f in (('read',lambda z:np.ones(len(z),bool)),('clear',lambda z:(z['c1.0']==z.cub_t33).to_numpy()),('strict',lambda z:(z['c1.5']==z.cub_t33).to_numpy())):
        s=q[f(q)]
        if len(s)<40: continue
        found=fit_alpha(tab(s));T=[];S=[]
        for al,z in R[R.k_t33.between(6,12)].groupby('al'):
            z=z[f(z)];w=wt(s,z);keep=w>0;z,w=z[keep],w[keep];S.append(fit_alpha(tally(z.cub_t33,z.k_t33,6,12,True,w)));kt=z.k.between(6,12).to_numpy();T.append(fit_alpha(tally(z.true[kt],z.k[kt],6,12,True,w[kt])))
        S=np.maximum.accumulate(S);o[how]=dict(n=len(s),found=found,sim_read=list(map(float,S)),sim_true=list(map(float,T)),drawn=float(np.interp(found,S,T)))
    return name,o
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup]
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8];C=pd.read_parquet('work/o_chairs_open.parquet');K=pd.read_parquet('work/o_sketch_open.parquet');K=K[K.share>=.8];T=pd.read_parquet('work/signs_sym.parquet')
    G=[('all',E),('person',E[E.mclass=='anthropomorph']),('painted',E[E.technique=='painting']),('hunter',E[E.mclass=='hunter_warrior']),('rider',E[E.mclass=='rider']),('sun',E[E.mclass=='sun_wheel']),('stupa',E[E.mclass=='stupa']),('geometric',E[E.mclass=='geometric']),('elk',E[E.mclass=='elk_moose']),('deer',E[E.mclass=='deer']),('four-legged',E[E.mclass=='quadruped_other']),('goat',E[E.mclass=='caprid']),('weapon',E[E.mclass=='weapon']),('ship',E[E.mclass=='bronze_age_ship']),('mammals',M[M.set.str.contains('mammal')]),('other animals',M[~M.set.str.contains('mammal|plant')]),('plants',M[M.set.str.contains('plant')]),('chairs',C),('sketches',K),('hieroglyphs',T[T.set=='hiero']),('icons',T[T.set.isin(['games','mdi'])])]
    G=[(n,q) for n,q in G if 'maxr' in q.columns or print('no thickness',n)];O=dict(Parallel(4)(delayed(group)(*g) for g in G));json.dump(O,open('work/matched3.json','w'),indent=1)
    for n,o in O.items(): print(f'{n:14s} '+' | '.join(f"{h}: n {v['n']} found {v['found']:.2f} -> drawn {v['drawn']:.2f}  (read at drawn "+' '.join(f'{t:.2f}:{s:.2f}' for t,s in zip(v['sim_true'],v['sim_read']))+')' for h,v in o.items()))
