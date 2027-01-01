import sys;sys.path.insert(0,'work')
from openw import *
E=sets()[0];G=E[(E['c1.0']==E.cub_t33)&(E.mclass=='caprid')];s=G.source.astype(str)
for n,q in (('Syunik',G[s=='armenia-syunik']),('Geghama',G[s.str.contains('geghama')]),('Altai',G[s.str.contains('altai|kalbak|kyzyl')]),('Indus',G[s.str.contains('manp|hodar|thalpan|indus')])): print(n,len(q),'breadth median %.3f'%(2*q.maxr.median()))
