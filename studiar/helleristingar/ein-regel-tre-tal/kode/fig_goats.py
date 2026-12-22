"""One animal, three accents: goats, sheep and ibexes with seven or eight limbs from Armenia, the upper Indus and the Altai, drawn by lot among the clear ones. Black: every limb on one line. Beside each place: how many of 100 have that, with its interval, and what the count gives."""
import sys,json;sys.path.insert(0,'work')
from accents import *
from draw import *
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');A=D[usable(D)&~D.dup&D.k_t33.between(6,12)].copy();A['by']=A.source.astype(str)+'|'+A.site.astype(str);E=A[(A['c1.0']==A.cub_t33)&(A.mclass=='caprid')]
    G=[('Syunik, Armenia',E[E.source=='armenia-syunik']),('The upper Indus, Pakistan',E[E.country=='PK']),('The Altai, Russia',E[E.source.isin(['altai-kyzyl-kel','kalbak-tash-kubarev'])])]
    n=15;rows=2;W=141;cw=W/n;rh=9.6;head=9.5;gap=3.2;H=3*(head+rows*rh)+2*gap+6.5;fig=page(W,H);ax=canvas(fig);y=H;x0,x1=84,W-1;X=lambda w:x0+(x1-x0)*w;out={};LN={k:list(forms(k,True))[int(np.atleast_1d(ONE_[k])[0])] for k in KK};PL={k:float(np.asarray(LAW[k])[np.atleast_1d(ONE_[k])[0]]) for k in KK}
    for j,(t,q) in enumerate(G):
        q=q[q.k_t33.isin([7,8])].reset_index(drop=True);L=np.array([LN[k]==c for k,c in zip(q.k_t33,q.cub_t33)]);g=list(q.groupby('by').indices.values());rng=np.random.default_rng(1);b=[L[np.concatenate([g[i] for i in rng.integers(len(g),size=len(g))])].mean() for _ in range(2000)];r=dict(n=len(q),w=float(L.mean()),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)),count=float(q.k_t33.map(PL).mean()));out[t]=r;print(t,r);c=y-4.2-(5 if j==0 else 0)
        if j==0: ax.text(X(0),y-1.9,'0',fontsize=8.6,ha='center',va='center',color=INK);ax.text(X(.5),y-1.9,'every limb on one line',fontsize=8.6,ha='center',va='center');ax.text(X(1)+1,y-1.9,'100',fontsize=8.6,ha='right',va='center');y-=5
        ax.text(0,c,t,fontsize=10,weight='semibold',va='center');ax.text(56,c,f'{len(q)} goats',fontsize=9.2,va='center');ax.plot([X(0),X(1)],[c,c],color='#c4c4c4',lw=.5,zorder=1);[ax.plot([X(v)]*2,[c-.8,c+.8],color='#c4c4c4',lw=.5,zorder=1) for v in (0,.5,1)]
        ax.plot([X(r['count'])]*2,[c-1.5,c+1.5],color=INK,lw=.7,zorder=2)
        if j==0: ax.text(X(r['count'])-1,c-1.5,'the count',fontsize=8.6,ha='right',va='top')
        ax.plot([X(r['lo']),X(r['hi'])],[c,c],color=INK,lw=1.1,zorder=2);ax.plot(X(r['w']),c,'o',ms=5.6,color=INK,mec='white',mew=.6,zorder=3);ax.text(X(r['w']),c-1.5,f"{100*r['w']:.0f}",fontsize=8.6,ha='center' if j<2 else 'left',va='top')
        z=q.assign(L=L).sample(n*rows,random_state=12)
        for i,x in enumerate(z.itertuples()): figure(ax,x.id,(i%n+.5)*cw,y-head-(i//n+.5)*rh,8.3,INK if x.L else '#a8a8a8')
        y-=head+rows*rh+gap;out[t]['drawn']=z.id.tolist();out[t]['drawn_rows']=int(z.L.sum());print('   drawn: every limb on one line in',int(z.L.sum()),'of',len(z))
    fig.savefig('work/figs/goats.pdf');fig.savefig('work/figs/goats.png',dpi=150);json.dump(out,open('work/goats.json','w'),indent=1,default=float);print(H)
