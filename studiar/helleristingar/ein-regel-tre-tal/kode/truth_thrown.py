"""Where the truth is known: lines thrown at equal chance, drawn as thick as the figures, and read. How often is the number of limbs right, and the form?"""
import sys;sys.dont_write_bytecode=True
sys.path.insert(0,'work')
from openw import *
E,M,C,S,Z=sets();T=pd.concat(Z.values(),ignore_index=True)
print(T.columns.tolist()[:14],len(T))
T['ct']=[cn(x) if isinstance(x,str) else None for x in T.true];T['kt']=[None if c is None else sum(len(v)==1 for v in read(c).values()) for c in T.ct]
T['clear']=[isinstance(a,str) and cn(a)==cn(b) for a,b in zip(T.c10,T['read'])];T['cr']=[cn(x) for x in T['read']]
for n,q in (('all',T),('clear',T[T.clear])):
    q=q[q.ct.notna()];d=q.kr-q.kt
    print(f"{n:6s} n {len(q)} | number of limbs read right {100*(d==0).mean():.0f} of 100, one too few {100*(d==-1).mean():.0f}, two or more too few {100*(d<-1).mean():.0f}, too many {100*(d>0).mean():.0f} | form read right {100*(q.ct==q.cr).mean():.0f} of 100 | when the number is right, the form is right {100*(q.ct==q.cr)[d==0].mean():.0f}")
    for k in (6,7,8,10,12):
        z=q[q.kr==k];print('     read with',k,'limbs',len(z),'form right',round(100*(z.ct==z.cr).mean()),'number right',round(100*(z.kr==z.kt).mean()))
