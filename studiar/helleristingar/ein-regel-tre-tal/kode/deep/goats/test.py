"""test.py 0|1: three predictions about the goats of one half. A goat counts if its horn can be read (parts.tidy). Lengths are in backs: from the hindmost leg to the foot of the horn."""
import sys;sys.path.insert(0,'deep/goats')
WHICH=int(sys.argv[1]);sys.argv=sys.argv[:1]
from parts import *
t=table(WHICH);t=t[t.reg!='other'].copy();t['ly']=[foot(lines()[f]) for f in t.id];t=tidy(t);M=lambda c:{r:float(np.exp(t.loc[t.reg==r,c].median())) for r in R4};h,l=M('horn'),M('leg');n=t.reg.value_counts().to_dict();B=['Syunik','Indus','Altai']
print('half',WHICH,'goats',len(t),{r:n.get(r,0) for r in R4});print('horn',{r:round(h[r],2) for r in R4});print('leg ',{r:round(l[r],2) for r in R4})
say=lambda x:'held' if x else 'fell'
a,b=h['Syunik']/h['Altai'],h['Syunik']/h['Indus'];print(f'1. The horn has the accent. Syunik over the Altai {a:.2f} (at least 1.25), over the upper Indus {b:.2f} (at least 1.10):',say(a>=1.25 and b>=1.10))
v=[l[r] for r in B];m=max(v)/min(v);print(f'2. The leg has none. Longest median leg of the three over the shortest {m:.2f} (at most 1.15):',say(m<=1.15))
s={r:float((t.side[t.reg==r]>0).mean()) for r in R4};p=float((t.side>0).mean());print(f'3. They look right. {p:.3f} of all (at least .55), and more than half in each of the three:',{r:round(s[r],3) for r in R4},say(p>=.55 and min(s[r] for r in B)>.5))
