"""Table 4: chairs by time, both sets, and how many of 100 have only two limbs"""
import sys;sys.argv=sys.argv[:1];sys.path[:0]=['g12','work','v11']
from chairs_times import crowd
D=crowd();T=[('before 1700',0,1700),('1700–1899',1700,1900),('1900–1924',1900,1925),('1925–1939',1925,1940),('1940–1959',1940,1960),('1960–1974',1960,1975),('1975 on',1975,2100)];o=[]
for n,a,b in T:
    z=[D[(D.set==s)&(D.year>=a)&(D.year<b)] for s in (1,2)] if False else [D[(D['set']==s)&(D.year>=a)&(D.year<b)] for s in (1,2)];o.append(f"{n}&{len(z[0])}&{100*(z[0].k==2).mean():.0f}&{len(z[1])}&{100*(z[1].k==2).mean():.0f}\\\\")
z=[D[D['set']==s] for s in (1,2)];o[-1]+='[2.5pt]';o.append(f"all&{len(z[0]):,}&{100*(z[0].k==2).mean():.0f}&{len(z[1]):,}&{100*(z[1].k==2).mean():.0f}\\\\");open('g12/table4.tex','w').write('\n'.join(o)+'\n');print('\n'.join(o))
