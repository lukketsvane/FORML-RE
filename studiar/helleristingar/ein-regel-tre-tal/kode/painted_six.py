import sys;sys.path.insert(0,'work')
from base import *
D=pd.read_parquet('work/D.parquet');U=D[usable(D)&~D.dup];E=U[U.k_t33.between(6,12)&(U['c1.0']==U.cub_t33)];s=E.source.astype(str)
q=E[(E.technique=='painting')&(E.k_t33==6)];br=q.source.astype(str).str.contains('brandberg');print('painted six',len(q),'Brandberg',br.sum(),'countries',q.country.nunique(),q.country.value_counts().to_dict(),'others by kind',q[~br].catalogue.value_counts().head(14).to_dict());print('Brandberg kinds',q[br].catalogue.value_counts().head(12).to_dict())
p=E[E.technique=='painting'];print('painted clear',len(p),'countries',p.country.nunique(),'Brandberg',p.source.astype(str).str.contains('brandberg').sum());a=U[U.technique=='painting'];print('all painted kept',len(a),'of',len(U),round(100*len(a)/len(U),1),U.technique.value_counts(normalize=True).round(3).head(8).to_dict())
print('6-12 all',U.k_t33.between(6,12).sum(),'clear',len(E));c=E.country.value_counts(normalize=True);print('five',c.head(5).round(3).to_dict(),round(c.head(5).sum(),3))
t=E[E.technique=='painting'];print('elk among painted six?',q[q.title.astype(str).str.contains('elk|Elk|moose',regex=True)|q.catalogue.astype(str).str.contains('elk|deer|cervid')].shape, q[q.catalogue.astype(str).str.contains('deer|elk')][['i','country','site','catalogue']].head(8).to_string())
