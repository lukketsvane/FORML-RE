"""The limits of Table 1 once more, when whole books are picked anew by lot instead of whole places, and when a book that names no site counts as one place"""
import sys,re;sys.path[:0]=['work','v11'];sys.argv=['x']
import warnings;warnings.filterwarnings('ignore')
from weight import *
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup].copy();s=E.source.astype(str);E['by']=s+'|'+E.site.astype(str);E['page']=E.by.str.contains(r'\bpp?\.\s*\d',regex=True);E['one']=E.by.str.replace(r',?\s*pp?\.\s*[\d\-–,/ ]+\)?','',regex=True)
Q=pd.read_pickle('v11/Q.pkl');MAN=['anthropomorph','hunter_warrior'];CL=E.k_t33.between(6,12)&(E['c1.0']==E.cub_t33)
S={'people whose names stand':E[E.id.isin(Q[Q.mclass.isin(MAN)].id)],'people, all clear ones':E[E.catalogue.isin(MAN)],'goats':E[E.mclass=='caprid'],'other four-legged':E[E.mclass=='quadruped_other'],'ships':E[E.mclass=='bronze_age_ship'],'paintings':E[E.technique=='painting']}
def row(n,q):
    q=q[CL.reindex(q.index)];r=[kind(n,q,b,4000)[1] for b in ('by','one','source')]
    return f"{n:26s} {len(q):5d} figures, {q.by.nunique():4d} places, {q.by[q.page].nunique():4d} of them pages, {q.one.nunique():4d} if a book is one, {q.source.nunique():3d} books and archives | weight {r[0]['w']:.2f} | limits by place {r[0]['lo']:.2f} to {r[0]['hi']:.2f}, a book as one {r[1]['lo']:.2f} to {r[1]['hi']:.2f}, by source {r[2]['lo']:.2f} to {r[2]['hi']:.2f}"
if __name__=='__main__':
    P=E[E.catalogue.isin(MAN)&E.k_t33.between(6,8)];print('people with six to eight limbs',len(P),'from',P.by.nunique(),'places,',P.by[P.page].nunique(),'of them pages,',P.one.nunique(),'if a book is one,',P.by[~P.page].nunique(),'named sites')
    print(*Parallel(3)(delayed(row)(n,q) for n,q in S.items()),sep='\n')
