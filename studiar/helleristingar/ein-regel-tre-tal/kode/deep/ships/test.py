"""test.py 0|1. Three predictions about ships, fixed on half 0."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/ships')
from table import *
from stats import *
h=int(sys.argv[1]);t=good(table(h));m=onrocks(t,scenes());print(f'half {h}: {len(t)} ships read, {len(m)} of them in {m.scene.nunique()} drawings with another, {m.rock.nunique()} rocks')
def say(n,s,v,ok,th): print(f'{n}. {s}: {v:.2f} (threshold {th})',' held' if ok else ' fell')
g=slope(m,'gp');say(1,'the gap between strokes goes with the length of the ship, on one rock, by the power',g,g<=.30,'at most .30; copies made larger or smaller would give 1')
p=slope(m,'post');say(2,'the higher post goes with the length by a power greater than that of the gap, by',p-g,p-g>=.45,'at least .45')
r=beside([c for c in t.c if len(c)>=8]);say(3,'a gap goes with the gap beside it, over shuffled gaps, by',r.mean(),r.mean()>=.09,'at least .09; a hull divided beforehand would give less than 0')
