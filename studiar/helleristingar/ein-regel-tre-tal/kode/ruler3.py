"""The ruler, with both cuts: alpha for every kind of thing, as read and with every joint clear, with intervals from resampled sites (rock), words (sketches) or things."""
import sys,json,pickle;sys.path.insert(0,'work')
from base import *;from openjoints3 import rows
from joblib import Parallel,delayed
def ci(q,by,B=300,seed=1):
    rng=np.random.default_rng(seed);g=[v for v in q.groupby(by).indices.values()] if by else [np.array([i]) for i in range(len(q))];a=[]
    for _ in range(B): i=np.concatenate([g[j] for j in rng.integers(len(g),size=len(g))]);a.append(fit_alpha(tab(q.iloc[i])))
    return [float(np.percentile(a,2.5)),float(np.percentile(a,97.5))]
def true_score(q,B=300):
    rng=np.random.default_rng(4);N=q.k_t33.value_counts().to_dict();v=[explained({k:rng.multinomial(N[k],LAW[k]).astype(float) for k in N},LAW) for _ in range(B)];return [float(np.mean(v)),float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
def one(name,q,by):
    q=q[q.k_t33.between(6,12)].reset_index(drop=True);r={}
    for n,z in (('read',q),('clear',q[q['c1.0']==q.cub_t33].reset_index(drop=True)),('strict',q[q['c1.5']==q.cub_t33].reset_index(drop=True))):
        if len(z)<34: continue
        O=tab(z);r[n]=dict(n=len(z),alpha=float(fit_alpha(O)),ci=ci(z,by),rows=float(fit1(lambda w:loglik(O,rows(w)),0.,.98,50)),count=float(explained(O,LAW)),ends=float(explained(O,grow(1e-6,12))),true=true_score(z),one_axis=float(sum((O[k][ONE_[k]].sum() for k in O))/len(z)),one_axis_count=float(sum(O[k].sum()*LAW[k][ONE_[k]].sum() for k in O)/len(z)))
    return name,r
from openjoints_run import ONE as ONE_
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);J=[]
    m=lambda f:E[E.mclass.str.contains(f,na=False)]
    print(E[E.k_t33.between(6,12)].mclass.value_counts().head(26).to_dict())
    for n,q in [('rock',E),('person',E[E.mclass=='anthropomorph']),('human',E[E.family=='human']),('hunter',E[E.mclass=='hunter_warrior']),('rider',E[E.mclass=='rider']),('painted',E[E.technique=='painting']),('sun',E[E.mclass=='sun_wheel']),('stupa',E[E.mclass=='stupa']),('geometric',E[E.mclass=='geometric']),('elk',E[E.mclass=='elk_moose']),('deer',m('deer|cervid')),('four-legged',E[E.mclass=='quadruped_other']),('goat',E[E.mclass=='caprid']),('weapon',m('weapon')),('ship',E[E.mclass=='bronze_age_ship']),('animal',E[E.family=='animal']),('vessel',E[E.family=='vessel']),('symbol',E[E.family=='symbol'])]: J.append((n,q,'by'))
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8];J+=[('mammals',M[M.set.str.contains('mammal')],None),('other animals',M[~M.set.str.contains('mammal|plant')],None),('plants',M[M.set.str.contains('plant')],None)]
    J.append(('chairs',pd.read_parquet('work/o_chairs_open.parquet'),None));J.append(('noise',pd.DataFrame(pickle.load(open('work/moreblobs.pkl','rb')),columns=['k_t33','cub_t33','c1.0','c1.5']),None))
    K=pd.read_parquet('work/o_sketch_open.parquet');J.append(('sketches',K[K.share>=.8],'set'));T=pd.read_parquet('work/signs_sym.parquet');J+=[('signs',T[T.set.isin(['hiero','games','mdi'])],None),('hieroglyphs',T[T.set=='hiero'],None),('icons',T[T.set.isin(['games','mdi'])],None)]
    R=dict(Parallel(4)(delayed(one)(*j) for j in J));json.dump(R,open('work/ruler3.json','w'),indent=1)
    for n,r in R.items(): print(f'{n:14s} '+' | '.join(f"{c}: n {v['n']:5d} a {v['alpha']:.2f} [{v['ci'][0]:.2f}-{v['ci'][1]:.2f}] rows {v['rows']:.2f} count {v['count']:.2f} (a true count {v['true'][0]:.2f} [{v['true'][1]:.2f}-{v['true'][2]:.2f}]) ends {v['ends']:.2f} one axis {v['one_axis']:.2f}/{v['one_axis_count']:.2f}" for c,v in r.items()))
