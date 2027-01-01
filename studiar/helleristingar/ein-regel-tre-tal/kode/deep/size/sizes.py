"""The table of sizes: one line a figure, its size in the units of its own drawing. g = the drawing (Nordic) or the plate (books)."""
import sys,os;sys.path.insert(0,'work')
from deep import *
KIND={'bronze_age_ship':'ship','anthropomorph':'person','hunter_warrior':'person','quadruped_other':'beast','elk_moose':'beast','deer':'beast','reindeer':'beast','horse':'beast','bovid':'beast','caprid':'goat','stone_age_boat':'boat'}
def table(half):
    d=everything();d=d[d.ok&(d.half2==half)].copy();l=limbs();l=l[l.id.isin(d.id)];g=l.groupby('id');d=d.merge(pd.DataFrame({'lb':g.w.median(),'b0':g.b.median(),'pmin':g.p.min(),'pmed':g.p.median(),'psum':g.p.sum()}),left_on='id',right_index=True,how='left')
    s=scenes();s=s[s.id.isin(d.id)].drop_duplicates('id').set_index('id');P=paths()
    V={i:[float(z) for z in P[i][0].split()[2:]] for i in d.id if i in P}
    d['book']=~d.source.str.startswith('archive')&~d.source.str.startswith('shfa')
    d['W']=d.id.map(lambda i:V[i][0] if i in V else np.nan);d['Hh']=d.id.map(lambda i:V[i][1] if i in V else np.nan)
    m=d.id.isin(s.index);d.loc[m,'W']=d.id[m].map(s.x1-s.x0);d.loc[m,'Hh']=d.id[m].map(s.y1-s.y0);d['nordic']=m
    d['g']=np.where(m,d.id.map(s.scene),np.where(d.book,d.rock,''));d=d[d.g!=''].copy()
    d['L']=d[['W','Hh']].max(axis=1);d['mb']=d.area/(d['len']*496*496)*1.0*d.L   # mean breadth: ink over length of the middle lines
    d['mb']=d['area']/(d['len']*d[['w','h']].max(axis=1)**2)*d.L
    d['wl']=d.lb*d.L;d['kind']=d.mclass.map(KIND);d['T']=d['len']*d.L;return d
