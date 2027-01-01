"""Do misread figures flatter the count? The same numbers on clear figures that are also solid: one piece, hardly any hole, a smooth edge, so that the outline is the figure and not a broken contour."""
import sys,json;sys.path.insert(0,'work')
from base import *;from dist import mis,chance;from openjoints3 import rows;from clearcurve import share,O1
from draw import *;from axis import axis
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,12)&(D['c1.0']==D.cub_t33)].copy();E['by']=E.source.astype(str)+'|'+E.site.astype(str);E['solid']=(E.share>=.97)&(E.ink/E.area>=.95)&(E.holes<=1)&(E.rough<1.12)
print('clear',len(E),'solid',int(E.solid.sum()),round(E.solid.mean(),2));rng=np.random.default_rng(3);R={}
def ci(q,B=200):
    g=list(q.reset_index(drop=True).groupby('by').indices.values());r=np.random.default_rng(1);z=q.reset_index(drop=True);a=[fit_alpha(tab(z.iloc[np.concatenate([g[j] for j in r.integers(len(g),size=len(g))])])) for _ in range(B)];return [float(np.percentile(a,2.5)),float(np.percentile(a,97.5))]
for n,m in (('all',E.k_t33>0),('people',E.mclass=='anthropomorph'),('painted',E.technique=='painting'),('four-legged',E.mclass=='quadruped_other'),('geometric',E.mclass=='geometric'),('goats',E.mclass=='caprid'),('ships',E.mclass=='bronze_age_ship')):
    for c,q in (('clear',E[m]),('solid',E[m&E.solid]),('not solid',E[m&~E.solid])):
        if len(q)<40: continue
        O=tab(q);N={k:int(o.sum()) for k,o in O.items() if o.sum()>0};O={k:O[k] for k in N};w=fit1(lambda w:loglik(O,rows(w)),0.,.98,50);s=share(q.reset_index(drop=True),range(6,13),B=100);R[f'{n} {c}']=dict(n=len(q),alpha=float(fit_alpha(O)),ci=ci(q),off=mis(O,LAW),chance=chance(N,LAW,rng,200),w=float(w),off_rows=mis(O,rows(w)),chance_rows=chance(N,rows(w),rng,200),curve={k:v for k,v in s.items()})
        v=R[f'{n} {c}'];print(f"{n:12s}{c:10s} n {v['n']:5d} alpha {v['alpha']:.2f} [{v['ci'][0]:.2f}-{v['ci'][1]:.2f}] off {100*v['off']:.1f} (chance {100*v['chance'][0]:.1f}, {100*v['chance'][1]:.1f}) rows {v['w']:.2f} off {100*v['off_rows']:.1f} (chance {100*v['chance_rows'][0]:.1f}) | "+' '.join(f'{k}:{100*x[1]:.0f}({x[0]})' for k,x in s.items()),flush=True)
json.dump(R,open('work/solid.json','w'),indent=1)
q=E[E.solid].sample(60,random_state=61)
for s in range(3):
    z=q.iloc[20*s:20*s+20];W,H=250,212;fig=page(W,H);ax=canvas(fig)
    for j,x in enumerate(z.itertuples()): X=25+50*(j%5);Y=H-28-52*(j//5);figure(ax,x.id,X,Y,42,color='#b9b9b9');axis(ax,x.id,X,Y,42,color='#c00000',lw=1.);ax.text(X,Y-25.5,f'{20*s+j+1}: {x.k_t33} limbs  {x.mclass[:16]} {x.i}',fontsize=7,ha='center')
    fig.savefig(f'work/solid60_{s}.png',dpi=110)
