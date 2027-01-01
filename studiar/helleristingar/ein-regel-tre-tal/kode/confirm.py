"""The sealed predictions, as code. python confirm.py <half>. Half 0 was used to choose them; half 1 decides them."""
import sys,json;sys.path.insert(0,'work')
from base import *;from rivals import fam;from share import coincide,NAMES;from what import order,prep;
def load(half):
    D=pd.read_parquet('work/D.parquet');D['sitekey']=D.source+'|'+D.site.fillna('?');return D[usable(D)&~D.dup&(D.half==half)].reset_index(drop=True)
def tests(E):
    r={};O=tab(E);ok={}
    # 1 the count
    r['law']=explained(O,LAW);r['loglog'],r['forms_in_r']=corr(O,LAW);r['found']=int(sum((o>0).sum() for o in O.values()));r['possible']=int(sum(len(o) for o in O.values()));r['n']=int(sum(o.sum() for o in O.values()));r['misplaced']=misplaced(O,LAW)
    ok['1 the count']=r['law']>=.85 and r['loglog']>=.95 and r['found']>=76
    # 2 everywhere
    C=sorted(E.continent.unique());r['continents']={c:dict(law=explained(tab(E[E.continent==c]),LAW),alpha=fit_alpha(tab(E[E.continent==c])),n=int(E[E.continent==c].k_t33.between(6,12).sum())) for c in C}
    ok['2 everywhere']=len(C)==6 and all(v['law']>=.70 for v in r['continents'].values())
    # 3 where
    r['alpha']=fit_alpha(O);r['families']={f:dict(alpha=fit_alpha(tab(E[E.family==f])),law=explained(tab(E[E.family==f]),LAW)) for f in ('human','animal','vessel','symbol','scene_or_unclassified')};a={f:v['alpha'] for f,v in r['families'].items()};r['rivals']={n:explained(O,fam(O,n)[1]) for n in ('alpha','a','beta')}
    ok['3 where']=.58<=r['alpha']<=.73 and .42<=a['human']<=.58 and a['human']<a['animal']<a['vessel'] and a['vessel']>=.80 and r['rivals']['alpha']>max(r['rivals']['a'],r['rivals']['beta'])
    # 4 parts, not millimetres: figures with long limbs. Equal chance per length would give alpha .39 to .41 there, equal chance per stretch .49 to .52 (where2.py)
    from where2 import real;from joblib import Parallel,delayed
    M=E.set_index('i');Q=E[E.k_t33.between(6,12)&(E.split_t33==0)];l=pd.DataFrame(sum(Parallel(4)(delayed(real)(a,set(Q.i)) for a in range(4)),[]),columns=['i','c','k','l']).set_index('i').l;Q=Q.assign(l=Q.i.map(l));Q=Q[Q.groupby('k_t33').l.rank(pct=True)>.5]
    r['long_limbs']=dict(length=float(Q.l.median()),all=fit_alpha(tab(Q)),**{f:fit_alpha(tab(Q[Q.family==f])) for f in ('human','animal','vessel')});q=r['long_limbs'];ok['4 parts']=q['all']>=.52 and q['animal']>=.52 and q['vessel']>=.75 and q['human']>=.455
    # 5 when
    k=E.k_t33;r['stop']={i:float((k==i).sum()/(k>=i).sum()) for i in range(5,15)};m=k[(k>=6)&(k<=30)];r['h']=float(1/(m.mean()-5));ok['5 when']=all(.17<=v<=.30 for v in r['stop'].values())
    # 6 what
    L=pd.read_parquet('work/L.parquet');L=prep(L[L.i.isin(M.index)],M.k_t33);o=order(L,'lp');r['next']=float(o[:,1].mean());r['next_but_one']=float(o[:,2].mean());ok['6 what']=r['next']>=.10 and r['next_but_one']<=.03
    # 7 likeness without contact
    g=lambda x,**k:(lambda z:dict(zip(NAMES,z[0]),law=z[1]))(coincide(x,**k));r['same_form']=dict(all=g(E),within_motif=g(E,strata='mclass'),human=g(E[E.family=='human']));z=r['same_form'];a0,a3=NAMES[0],NAMES[3]
    ok['7 likeness']=z['all'][a3]/z['all'][a0]>=.90 and z['within_motif'][a3]/z['within_motif'][a0]>=.75 and all(abs(z['human'][n]-z['human']['law'])<=.05 for n in NAMES)
    # 8 a drawing, not a body
    R=pd.read_parquet('work/o_organisms.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});R=R[(R.share>=.8)&R.set.str.contains('mammal')&R.k_t33.between(6,12)];rng=np.random.default_rng(8);A=E[(E.family=='animal')&E.k_t33.between(6,12)];b=[]
    for _ in range(200):
        i=np.concatenate([rng.choice(A.index[A.k_t33==k],n) for k,n in R.k_t33.value_counts().items()]);b.append((explained(tab(A.loc[i]),LAW),fit_alpha(tab(A.loc[i]))))
    r['mammals']=dict(n=len(R),alpha=fit_alpha(tab(R)),law=explained(tab(R),LAW),carved_same_k=dict(alpha=float(np.mean([x[1] for x in b])),alpha_lo=float(np.percentile([x[1] for x in b],2.5)),law=float(np.mean([x[0] for x in b])),law_lo=float(np.percentile([x[0] for x in b],2.5))))
    m=r['mammals'];ok['8 a drawing']=m['carved_same_k']['alpha']-m['alpha']>=.40 and m['carved_same_k']['law']-m['law']>=.25
    # 9 the same number in new drawings: sketches 61 to 180 of every animal word, not opened before the plan was sealed
    import os
    if os.path.exists(f'work/o_fresh{HALF}.parquet'):
        S=pd.read_parquet(f'work/o_fresh{HALF}.parquet').rename(columns={'k':'k_t33','cub':'cub_t33'});S=S[S.share>=.8];r['sketches']=dict(n=int(S.k_t33.between(6,12).sum()),alpha=fit_alpha(tab(S)),law=explained(tab(S),LAW));q=r['sketches']['alpha'];ok['9 new drawings']=.50<=q<=.80 and abs(q-r['families']['animal']['alpha'])<abs(q-r['mammals']['alpha'])
    return r,{k:bool(v) for k,v in ok.items()}
if __name__=='__main__':
    h=HALF=int(sys.argv[1]);r,ok=tests(load(h));f=lambda x:float(x) if isinstance(x,(np.floating,np.integer)) else x;json.dump(dict(half=h,results=r,passed=ok),open(f'work/confirm{h}.json','w'),indent=1,default=f);print(json.dumps(r,indent=0,default=lambda x:round(float(x),3)).replace('\n',' '));print(ok)
