"""How often every limb sits on one line, by number of limbs. The curve is the count, the same in all six panels; the dots are what is found, with intervals from resampled sites."""
import sys,json;sys.path.insert(0,'work')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from clearcurve import *
from draw import *
if __name__=='__main__':
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.set.str.contains('mammal')&M.k_t33.between(6,12)].copy();M['by']=np.arange(len(M))
    C=E[(E['c1.0']==E.cub_t33)&E.k_t33.between(6,12)];G=[('People',C[C.mclass=='anthropomorph'],59335),('Painted figures',C[C.technique=='painting'],74494),('Other four-legged animals',C[C.mclass=='quadruped_other'],40736),('Goats, sheep and ibexes',C[C.mclass=='caprid'],39717),('Ships',C[C.mclass=='bronze_age_ship'],63783),('Real mammals',M,None)]
    X=np.arange(6,13);L=100*np.array([LAW[k][O1[k]] for k in X]);from alpha import grow;N=grow(1e-9,12);Y=100*np.array([N[k][O1[k]] for k in X]);out={}
    W,H=141,124;fig=page(W,H);ax=canvas(fig);w,h=36.5,37.5
    for n,(t,q,i) in enumerate(G):
        c,r=n%3,n//3;x0=9+c*46.5;y0=H-19-h-r*57;a=fig.add_axes([x0/W,y0/H,w/W,h/H]);[a.spines[s].set_visible(False) for s in ('top','right')]
        a.plot(X,L,'-',color=INK,lw=.9,zorder=2)
        if n==5: a.plot(X,Y,'--',color=INK,lw=.7,dashes=(4,2.6),zorder=2)
        S=share(q.reset_index(drop=True),range(6,13));out[t]={'n':len(q),**S}
        if n==5:
            S2=share(q[q['c1.0']==q.cub_t33].reset_index(drop=True),range(6,13));out[t+', clear']={'n':int((q['c1.0']==q.cub_t33).sum()),**S2}
            for k,(m,v,lo,hi) in S.items(): d=.16 if k in S2 else 0;a.plot([k+d]*2,[100*lo,100*hi],color=INK,lw=.7,zorder=3);a.plot(k+d,100*v,'o',ms=4.4,color='white',mec=INK,mew=.8,zorder=4)
            for k,(m,v,lo,hi) in S2.items(): a.plot([k-.16]*2,[100*lo,100*hi],color=INK,lw=.7,zorder=5);a.plot(k-.16,100*v,'o',ms=4.6,color=INK,mec='white',mew=.5,zorder=6)
        else:
            for k,(m,v,lo,hi) in S.items(): a.plot([k,k],[100*lo,100*hi],color=INK,lw=.7,zorder=3);a.plot(k,100*v,'o',ms=4.6,color=INK,mec='white',mew=.5,zorder=4)
        a.patch.set_alpha(0);a.set_xlim(5.5,12.5);a.set_ylim(0,102);a.set_xticks(X);a.set_yticks([0,25,50,75,100]);a.tick_params(length=2,width=.5,labelsize=9,pad=2)
        if c: a.set_yticklabels([])
        ax.text(x0-(9 if c==0 else 0),y0+h+7.2,t,fontsize=10,weight='semibold',va='center');ax.text(x0-(9 if c==0 else 0),y0+h+2.9,f'{len(q):,}'.replace(',','\u2009')+' figures' if n<5 else f'{len(q)} outlines, {int((q["c1.0"]==q.cub_t33).sum())} clear',fontsize=9.2,va='center')
        if i is not None:
            d=D.set_index('i').loc[i];figure(ax,d.id,x0+w-6 if n!=4 else x0+9,y0+h-6 if n!=4 else y0+7,11)
        if n==0: a.annotate('the count',(9.1,33),(7.0,13),fontsize=9,ha='left',va='center')
        if n==5: a.text(12.4,46,'the count',fontsize=9,ha='right',va='center');a.text(5.9,4.6,'ends only',fontsize=9,ha='left',va='center')
    ax.text(0,H-.5,'Of 100 figures, so many have every limb on one line',fontsize=9.5,va='top');ax.text(W/2,1.2,'number of limbs',fontsize=9.5,ha='center',va='bottom')
    fig.savefig('work/figs/curves.pdf');fig.savefig('work/figs/curves.png',dpi=150);json.dump(out,open('work/curves.json','w'))
    for t,v in out.items(): print(t,{k:(x if k=='n' else (x[0],round(100*x[1]),round(100*x[2]),round(100*x[3]))) for k,x in v.items()})
    print('count',L.round(1),'ends only',Y.round(1))
