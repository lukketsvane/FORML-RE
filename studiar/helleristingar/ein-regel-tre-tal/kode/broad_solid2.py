import sys;sys.path.insert(0,'work')
from broad import *
E,M,C,S,Z=sets();cl=lambda q:q[q['c1.0']==q.cub_t33];so=lambda A:A[(A.share>=.97)&(A.ink/A.area>=.95)&(A.holes<=1)&(A.rough<1.12)]
for n,m in (('animals',['caprid','quadruped_other']),('goats',['caprid']),('others',['quadruped_other']),('people',['anthropomorph']),('ships',['bronze_age_ship'])):
    A=so(cl(E[E.mclass.isin(m)]));r=slope(A,least=20,B=200);print(n,f"solid: twice as broad, within books: times {2**r['b']:.2f} [{2**r['lo']:.2f} {2**r['hi']:.2f}] n {r['n']} books {r['levels']} gain {r['gain']:.1f}")
