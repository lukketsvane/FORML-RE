"""The figures: one table of counts per place and form, for each kind and each cut."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'work')
import numpy as np,pandas as pd
from engine import *
from base import usable
def load():
    D=pd.read_parquet('work/D.parquet',columns=['id','country','site','mclass','technique','share','media_type','k_t33','cub_t33','c1.0','c1.5','c2.0','dup','source','continent','half','maxr','cl','family','archive']+[])
    D=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();D['place']=D.source.astype(str)+'|'+D.site.astype(str);D['f']=D.cub_t33.map(FIX);assert D.f.notna().all();D['f']=D.f.astype(int)
    D['clear']=D['c1.0']==D.cub_t33;D['strict']=D['c1.5']==D.cub_t33;return D
def others():
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[M.share>=.8].copy();M['place']=np.arange(len(M)).astype(str)
    C=pd.read_parquet('work/o_chairs_open.parquet').copy();C['place']=C.id.astype(str)
    S=pd.read_parquet('work/o_sketch_open.parquet');S=S[S.share>=.8].copy();S['place']=S['set']
    o=[]
    for T in (M,C,S):
        T=T[T.k_t33.between(6,12)].copy();T['f']=T.cub_t33.map(FIX).astype(int);T['clear']=T['c1.0']==T.cub_t33;T['strict']=T['c1.5']==T.cub_t33;o.append(T)
    return o
def goatplace(D):
    s=D.source.str.lower();return {'Syunik':D.source=='armenia-syunik','Geghama':s.str.contains('geghama'),'upper Indus':s.str.contains('manp|hodar|thalpan|indus'),'Altai':s.str.contains('altai|kalbak|kyzyl')}
def groups(D=None):
    D=load() if D is None else D;M,C,S=others();m=lambda c:D[D.mclass==c];br=D.source.str.lower().str.contains('brandberg');G={}
    G['ships']=m('bronze_age_ship');G['goats']=m('caprid');G['other four-legged']=m('quadruped_other');G['painted']=D[D.technique=='painting'];G['people']=m('anthropomorph')
    G['other real animals']=M[~M.set.str.contains('mammal|plant')];G['real mammals']=M[M.set.str.contains('mammal')];G['chairs']=C;G['sketches']=S;G['all rock']=D
    G['people, no Brandberg']=D[(D.mclass=='anthropomorph')&~br];G['painted, no Brandberg']=D[(D.technique=='painting')&~br]
    g=G['goats']
    for n,q in goatplace(g).items(): G['goats '+n]=g[q]
    return G
def counts(q,cut='clear'):
    """places x forms"""
    q=q[q[cut]] if cut else q;pl,i=np.unique(q.place.to_numpy(str),return_inverse=True);X=np.zeros((len(pl),NF));np.add.at(X,(i,q.f.to_numpy()),1);return pl,X
if __name__=='__main__':
    D=load();print('usable 6-12',len(D),'clear',D.clear.sum(),'strict',D.strict.sum());G=groups(D)
    for n,q in G.items():
        for cut in ('clear','strict'):
            pl,X=counts(q,cut);t=X.sum(1);o=np.argsort(-t);print(f'{n:24s} {cut:6s} n {int(t.sum()):5d} places {len(pl):4d} | by k',nk(X.sum(0)).astype(int).tolist(),'| largest places',[f'{pl[j][:46]}:{int(t[j])}' for j in o[:3]],'| eff.',round(t.sum()**2/(t**2).sum(),1))
    b=D[D.source.str.lower().str.contains('brandberg')];print('brandberg sources',b.source.unique()[:10],len(b))
    g=G['goats'];print(g[g.clear].source.value_counts().head(25))
