"""usage: test.py 0|1 . On one rock, does a longer ship have more strokes (adding) or larger ones (stretching)?
Ships: called bronze_age_ship, usable, at least five limbs, four strokes that a level line cuts apart, not a rough tracing; three or more in one drawing.
If ships were only blown up, the crew would grow with the power 0 of the length and the step from stroke to stroke with the power 1. If they only added, 1 and 0. The thresholds were fixed on half 0."""
import sys;sys.path.insert(0,'deep/rocks')
from common import *
h=int(sys.argv[1]);q=good(h);q['crew']=q.c-2;q['gap']=[step(placed(r.path,r.a,r.tx,r.ty),r.turn)*r.L for r in q.itertuples()];g=q[q.gap.notna()]
print(f'half {h}: {len(q)} ships, {q.draw.nunique()} drawings, {q.site.nunique()} rocks')
say=lambda ok:'held' if ok else 'fell'
a=grow(g,'gap');print('1. the step from stroke to stroke grows with less than the power .40 of the length: %.2f (%.2f to %.2f) %s'%(*a,say(a[0]<.40)))
b=grow(q,'crew');print('2. the crew (strokes less the two stems) grows with more than the power .55 of the length: %.2f (%.2f to %.2f) %s'%(*b,say(b[0]>.55)))
c=couples(q.assign(m=q.c));s=np.average(c.share,weights=c.pairs);print('3. of two ships on one rock, one at least half as long again as the other, the longer has more strokes in more than 75 of 100 pairs: %.0f of 100, %d pairs, %d drawings %s'%(100*s,c.pairs.sum(),len(c),say(s>.75)))
