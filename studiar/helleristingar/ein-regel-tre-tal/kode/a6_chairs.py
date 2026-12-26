"""Point 6: the chairs. One of each design; the stricter cut; which pairs are the two corners of a flat back; one maker."""
import sys;sys.path.insert(0,'work')
from a2_kinds import *
C=pd.read_parquet('work/chairs_thick.parquet');C['clear']=C['c1.0']==C.cub_t33;C['strict']=C['c1.5']==C.cub_t33;c=C[C.clear].copy();c['i']=idx(c.k_t33,c.cub_t33);c['p']=[PAIR[k][IX[k][x]] for k,x in zip(c.k_t33,c.cub_t33)]
D_={'O60659':'Eyre set','O1135719':'Eyre set','O1135720':'Eyre set','O1135721':'Eyre set','O1273517':'Eames DSS','O182429':'Eames DSS','O182430':'Eames DSS','NMK.2016.0141':'Mini Curve','NMK.2016.0142':'Mini Curve'};c['design']=[D_.get(x,x) for x in c.id];c['maker']=['Eames' if x in('Eames DSS','O144065') else x for x in c.design]
corner={'OK-08608B','O60659','O59211','O372143','O371713','O186502','OK-09689','O1135721','O1135720','O1135719','O112502'}
def s(q,g):
    x=ci(q.i.to_numpy(),q[g],800);z=q[q.k_t33==6];return f'w {fit(q.i.to_numpy()):.2f} [{x[0]:.2f} {x[1]:.2f}] n {len(q)}; six limbs {len(z)}, three pairs {int((z.p==3).sum())}'
print('as claimed',s(c,'id'));print('resampled by design',s(c,'design'));u=c.drop_duplicates('design');print('one of each design',s(u,'id'));print('resampled by maker',s(c,'maker'))
z=c[~c.id.isin(corner)];print('without the 11 seen from the front, where two of the six ends are corners of the back',s(z,'id'),'| one of each design',s(z.drop_duplicates('design'),'id'))
t=c[c.strict];print('stricter cut',s(t,'id'),'| one of each design',s(t.drop_duplicates('design'),'id'))
o=C.copy();o['i']=idx(o.k_t33,o.cub_t33);print('all as read, 6 to 12 limbs: w %.2f, n %d; clear %d'%(fit(o.i.to_numpy()),len(o),len(c)))
from math import comb
n6=c[(c.k_t33==6)];q=n6.drop_duplicates('design');a,b=int((q.p==3).sum()),len(q);print('by the count, chance of %d or more of %d with three pairs: %.2g (one in seven), %.2g (one in five)'%(a,b,*[sum(comb(b,j)*x**j*(1-x)**(b-j) for j in range(a,b+1)) for x in (1/7,1/5)]))
sel=R.clear.to_numpy();want=np.bincount(c.k_t33,minlength=13)/len(c);b0=thick(R,C.maxr);y=curve(b0,want,sel);x=wts(1.,b0,limbs(1.,b0,want,sel));print('drawings as thick as the chairs: the count reads as %.2f, effective number %.0f'%(y[list(GW).index(1.)],x[sel].sum()**2/(x[sel]**2).sum()),'| drawn w for read 8:',back(y,8.),'read at drawn 8 and 16:',y[-2:].round(2))
