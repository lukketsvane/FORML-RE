"""Counted against found, form by form. Clear figures only. a: all forms with 6 to 12 limbs. b: the forms with all limbs on one line set aside."""
import sys,json;sys.path.insert(0,'work')
from trees import parse
def forks(c):
    A=parse(c);return sum(sum(len(A[w])==1 for w in A[u])==2 for u in A if len(A[u])>1)
if __name__=='__main__':
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()): from clearcurve import *
    from draw import *;from fig_hand import axes
    from scipy.stats import beta
    W,H=141,79;fig=page(W,H);ax=canvas(fig);A=axes(fig,12,12,54,54);B=axes(fig,85,12,54,54);num=lambda n:f'{n:,}'.replace(',','\u2009');out={}
    q=E[(E['c1.0']==E.cub_t33)&E.k_t33.between(6,12)];O=tab(q);n=int(sum(o.sum() for o in O.values()));L=[]
    for k in range(6,13):
        for j in range(len(LAW[k])): L.append((100*LAW[k][j],100*O[k][j]/O[k].sum(),j==O1[k],O[k].sum()))
    L=np.array(L,float);r=L[:,2]>0
    C=E[(E['c1.0']==E.cub_t33)&E.k_t33.between(6,12)].reset_index(drop=True);Q,P=rest(tab(C));M=[]
    for k in Q:
        for j in range(len(P[k])):
            if P[k][j]>0: M.append((100*P[k][j],100*Q[k][j]/Q[k].sum(),Q[k][j],Q[k].sum()))
    M=np.array(M,float);M=M[M[:,0]<99.9];nb=int(sum(Q[k].sum() for k in Q if k>7))
    for a,X in ((A,L),(B,M)):
        a.set_xscale('log');a.set_yscale('log');a.plot([.05,100],[.05,100],color=INK,lw=.7,zorder=1);a.set_xlim(.016,130);a.set_ylim(.05,130);a.set_xticks([.1,1,10,100],['.1','1','10','100']);a.set_yticks([.1,1,10,100],['.1','1','10','100']);a.minorticks_off();a.set_xlabel('counted, of 100',fontsize=9.5,labelpad=2)
        z=X[:,1]==0;a.plot(X[z,0],np.full(z.sum(),.058),'|',color=INK,ms=5,mew=.8,zorder=3,clip_on=False);print('not found',int(z.sum()),'of',len(X))
    A.plot(L[~r,0],np.where(L[~r,1]>0,L[~r,1],np.nan),'o',ms=3.8,color=INK,mec='white',mew=.4,zorder=3);A.plot(L[r,0],L[r,1],'o',ms=4.4,mfc='white',mec=INK,mew=.8,zorder=4)
    for x,y,c,N in M:
        if c>0: B.plot([x,x],[100*beta.ppf(.025,c,N-c+1),100*beta.ppf(.975,c+1,N-c)],color='#b5b5b5',lw=.6,zorder=2)
    B.plot(M[:,0],np.where(M[:,1]>0,M[:,1],np.nan),'o',ms=3.8,color=INK,mec='white',mew=.4,zorder=3)
    A.set_ylabel('found, of 100',fontsize=9.5,labelpad=2);A.annotate('all limbs\non one line',(9.5,25),(.55,30),fontsize=9.2,ha='center',va='center',linespacing=1.)
    for x,l,t,u in ((0,'a','Every form',f'{num(n)} clear figures, {len(L)} forms'),(73,'b','Branched forms',f'{num(nb)} clear figures, {len(M)} forms')): ax.text(x,H-.5,l,fontsize=11,weight='semibold',va='top');ax.text(x+5,H-.9,t,fontsize=10,va='top');ax.text(x+5,H-5.6,u,fontsize=9.2,va='top')
    g=(M[:,1]>0);print('b: forms found',int(g.sum()),'log correlation %.3f'%np.corrcoef(np.log(M[g,0]),np.log(M[g,1]))[0,1],'inside own interval',np.mean([(beta.ppf(.025,c,N-c+1) if c>0 else 0)<=x/100<=beta.ppf(.975,c+1,N-c) for x,y,c,N in M]).round(3));g=L[:,1]>0;print('a: log correlation %.3f'%np.corrcoef(np.log(L[g,0]),np.log(L[g,1]))[0,1])
    fig.savefig('work/figs/count.pdf');fig.savefig('work/figs/count.png',dpi=150)
