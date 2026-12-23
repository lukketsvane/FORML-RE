"""Table 2 of the paper: what a pair weighs in each kind, clear figures with 6 to 12 limbs; and the same for lines thrown at equal chance and read by the program."""
import sys;sys.path.insert(0,'work')
from openw import *
import weight
R=json.load(open('work/weight.json'));E,M,C,S,Z=sets();T=pd.concat(Z.values(),ignore_index=True);T['cub_t33']=T.read;src=E.source.astype(str);o=E.mclass=='quadruped_other'
for n,q,by in (('thrown',T,None),('o Syunik',E[o&(src=='armenia-syunik')],'by'),('o Altai',E[o&src.str.contains('altai|kalbak|kyzyl')],'by')):
    q=q[['k_t33','c1.0','cub_t33']+([by] if by else [])];R[n]=weight.kind(n,q,by,B=300)[1]
f=lambda x:(f'{x:.2f}' if x<9.95 else f'{x:.0f}').lstrip('0');t=lambda n:f'{n:,}'.replace(',','\\,')
L=[('ships','Ships'),('goats','Goats, sheep and ibexes'),('Syunik','\\quad in Syunik'),('Geghama','\\quad in the Geghama Mountains'),('Indus','\\quad on the upper Indus'),('Altai','\\quad in the Altai'),('four-legged','Other four-legged animals'),('o Syunik','\\quad in Syunik'),('o Altai','\\quad in the Altai'),('painted','Painted figures'),('people','People'),('all','All figures on rock'),None,('thrown','Lines thrown by the count'),('sketches','Sketches, when finished'),('other animals','Other real animals'),('mammals','Real mammals'),('chairs','Chairs')]
out=[]
for x in L:
    if x is None: out[-1]+='\\hline';continue
    k,n=x;r=R[k];out.append(f"{n} & {t(r['n'])} & {f(r['w'])} & {f(r['lo'])} to {f(r['hi'])} & {r['off_count']:.0f} & {r['off']:.0f} & {r['luck']:.0f} & {r['three']} of {t(r['six'])} \\\\")
print('\n'.join(out));open('work/table2.tex','w').write('\n'.join(out)+'\n');json.dump({k:{a:b for a,b in v.items() if a!='boot'} for k,v in R.items()},open('work/table2.json','w'))
