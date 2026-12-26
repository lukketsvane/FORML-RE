"""Chairs with only two limbs, by the time they were made, without leaning on the dividing years of the plate: every five years by themselves, and in each set; then the seven times of the plate, and by luck alone how often the dip between the two waves would be as deep. Seen afterwards.
The last lines: the view. Of the second set (those the predictions were made for), rows found and rows by the count, square on and from the side."""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['g12','work','v11']
from chairs_times import crowd,T
from scipy.stats import fisher_exact
D=crowd();S={'both':D,'first':D[D['set']==1],'second':D[D['set']==2]};of=lambda q,a,b:(int((q[(q.year>=a)&(q.year<b)].k==2).sum()),int(((q.year>=a)&(q.year<b)).sum()))
for n,q in S.items(): print(n,'|',' '.join('%d: %d/%d'%(a,*of(q,a,a+5)) for a in range(1900,2015,5)))
for n,q in S.items(): print(n,'|',' '.join('%s %d'%(t,round(100*of(q,a,b)[0]/of(q,a,b)[1])) for t,a,b in T))
x=[of(D,1925,1940),of(D,1940,1960),of(D,1960,1975)]
for t,(a,n) in (('first wave',x[0]),('second wave',x[2])): m,k=x[1];print(t,'against the years between: by luck once in %.0e'%(1/fisher_exact([[a,n-a],[m,k-m]])[1]))
print('limbs on average',[(t,round(float(D[(D.year>=a)&(D.year<b)].k.mean()),1)) for t,a,b in T])
