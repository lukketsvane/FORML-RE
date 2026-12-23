"""Four flocks: every clear goat with seven limbs from four places. With seven limbs there are two forms, and the count gives the one with three pairs to one figure in three. Grey, limbs on one line; black, three pairs."""
import sys;sys.path.insert(0,'work')
from draw import *
from base import pd,usable
from weight import PAIR,IX
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.mclass=='caprid')&(D.k_t33==7)&(D['c1.0']==D.cub_t33)].copy();E['p']=[int(PAIR[7][IX[7][c]]) for c in E.cub_t33];s=E.source.astype(str)
J=[('Syunik, Armenia',E[s=='armenia-syunik']),('Geghama, Armenia',E[s.str.contains('geghama')]),('The Altai',E[s.str.contains('altai|kalbak|kyzyl')]),('The upper Indus',E[s.str.contains('manp|hodar|thalpan|indus')])]
PER,RH=21,6.3;PX=141/PER;H=sum(6.4+RH*-(-len(q)//PER) for _,q in J)+1;fig=page(141,H);ax=canvas(fig);y=H-.5
for n,q in J:
    q=q.sample(len(q),random_state=1);k=int((q.p==3).sum());ax.text(0,y-2.6,n,fontsize=9.2,va='center');ax.text(141,y-2.6,f'{k} of {len(q)}, one in {len(q)/k:.0f}',fontsize=9.2,va='center',ha='right',style='italic');y-=5.2
    for i,(d,p) in enumerate(zip(q.id,q.p)): figure(ax,d,PX*(i%PER+.5),y-RH*(i//PER+.5),5.7,color=INK if p==3 else '#a0a0a0')
    y-=RH*-(-len(q)//PER)+1.2
fig.savefig('work/figs/flocks.pdf');fig.savefig('work/figs/flocks.png',dpi=170);print([(n,len(q),int((q.p==3).sum())) for n,q in J],len(E),'clear goats with seven limbs, height',round(H,1))
