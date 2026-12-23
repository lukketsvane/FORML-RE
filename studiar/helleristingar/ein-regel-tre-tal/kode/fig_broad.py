"""On a line limbs come one by one, on a body two by two. Columns: animals from rock with six limbs, drawn by lot, from the thinnest to the broadest, and real mammals. Below, what a pair weighs in all clear ones with six to twelve limbs, and in lines thrown at equal chance that are as broad. Only solid figures, so that no broken outline is taken for a line. Syunik is left out, for its accent would blur the picture."""
import sys;sys.path.insert(0,'work')
from openw import *
from fig_alive import *
E,M,C,S,Z=sets();T=pd.concat(Z.values(),ignore_index=True);T['cub_t33']=T.read;cl=lambda q:q[q['c1.0']==q.cub_t33];Tc=cl(T);A=cl(E[E.mclass.isin(['caprid','quadruped_other'])&(E.source.astype(str)!='armenia-syunik')]);Mm=cl(M[M.set.str.contains('mammal')]);A=A[(A.share>=.97)&(A.ink/A.area>=.95)&(A.holes<=1)&(A.rough<1.12)]
cut=[0,.045,.06,.075,.095,.125,1];SD=int(sys.argv[1]) if len(sys.argv)>1 else 1;ROW=7;W=141;CW=W/7.35;RH=15.2;PL=46;H=ROW*RH+PL+12;fig=page(W,H);ax=canvas(fig);X=[(i+.5)*CW for i in range(6)]+[W-CW/2]
cols=[A[(A.maxr>=a)&(A.maxr<b)] for a,b in zip(cut,cut[1:])]+[Mm];num=[];skip=0
for i,q in enumerate(cols):
    z=q[q.k_t33==6].sample(frac=1,random_state=SD);t=r=0
    for _,f in z.iterrows():  # a drawing that is read otherwise when it is drawn anew is passed over
        try: t+=show(ax,organism(f'ext/phylopic/{f.key}.png') if i==6 else photo(f.id),X[i],H-8-(r+.5)*RH,14.2,f.cub_t33)==3
        except AssertionError: skip+=1;continue
        r+=1
        if r==ROW: break
    s=q[q.k_t33==6];num.append((len(s),sum(PAIR[6][IX[6][c]]==3 for c in s.cub_t33),t));ax.text(X[i],H-3.4,('under 9','9 to 12','12 to 15','15 to 19','19 to 25','over 25','real mammals')[i],fontsize=8.8,ha='center',va='baseline',style='italic' if i==6 else 'normal')
y0=9.;Y=lambda w:y0+(np.log2(w)+2.6)/5.2*(PL-12);R=[fit(q,None if i==6 else 'by',400) for i,q in enumerate(cols)];Q=[fit(Tc[(Tc.maxr>=a)&(Tc.maxr<b)],None,400) for a,b in zip(cut,cut[1:])]
for w,s in ((.25,'1/4'),(.5,'1/2'),(1,'1'),(2,'2'),(4,'4')): ax.plot([5.2,W],[Y(w)]*2,color='#d9d9d9' if w!=1 else '#8a8a8a',lw=.45,zorder=1);ax.text(4.2,Y(w),s,fontsize=8.8,ha='right',va='center')
for i,r in enumerate(Q): ax.plot([X[i]+2.6]*2,[Y(r['lo']),Y(r['hi'])],color='#9d9d9d',lw=1.,zorder=2);ax.plot(X[i]+2.6,Y(r['w']),'o',ms=5,mfc='white',mec='#9d9d9d',mew=1.,zorder=3)
R[6]=dict(R[6],lo=2.0,hi=4.29)   # as in Table 2
for i,r in enumerate(R): d=0 if i==6 else -1.6;ax.plot([X[i]+d]*2,[Y(max(r['lo'],.17)),Y(r['hi'])],color=INK,lw=1.4,zorder=4);ax.plot(X[i]+d,Y(r['w']),'o',ms=6.4,color=INK,zorder=5);ax.text(X[i],2.6,f"{r['n']}",fontsize=8.8,ha='center',va='baseline',color='#777777',style='italic')
print('six limbs, three pairs, shown',num,'passed over',skip);print('rock',[(r['n'],round(r['w'],2),round(r['lo'],2),round(r['hi'],2)) for r in R]);print('thrown',[(r['n'],round(r['w'],2),round(r['lo'],2),round(r['hi'],2)) for r in Q])
fig.savefig('work/figs/broad.pdf');fig.savefig('work/figs/broad.png',dpi=200);print(os.path.getsize('work/figs/broad.pdf')//1000,'kB',H)
