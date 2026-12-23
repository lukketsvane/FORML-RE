"""Shares on the rocks, as strips of real figures. In each strip the black part is as long as the share that was found; the line stands where the black would end by the count, or by luck alone. The figures are drawn by lot from those that were counted; in the rows of strokes, arms and looks (ratios_swap.json) they are chosen among those that the eye can check. usage: fig_ratios.py [seed]"""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/rings');sys.path.insert(0,'deep/ships');sys.path.insert(0,'deep/people');SD=int(sys.argv[1]) if len(sys.argv)>1 else 1;sys.argv=['x']
from base import *
import rings_black as HR
from deep import *
from draw import *
from trees import parse
from lay import level as shiplevel
import json
also_atlas();LG='#b0b0b0';ALT=json.load(open('work/ratios_swap.json')) if os.path.exists('work/ratios_swap.json') else {}
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
D=pd.read_parquet('work/D.parquet');D=D[~D.i.isin([59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956])];U=D[usable(D)&~D.dup];E=U[U.k_t33.between(6,12)&(U['c1.0']==U.cub_t33)].copy();E['pr']=E.cub_t33.map(pairs);whole=(E.share>=.97)&(E.ink/E.area>=.95)&(E.holes<=1)&(E.rough<1.12);W_=E[whole]
def forms_(q,k): q=q[q.k_t33==k];return list(q[q.pr>2].id),list(q[q.pr==2].id)
P_=W_[W_.technique=='painting'];Q=pd.read_pickle('work/E.pkl')
R=[('h','Let go: the black ends at the line.')]
r=np.random.default_rng(SD)
R+=[('f','Painted figures with six limbs','not all in a row','1 in 7','76 of 508',1/7,21,3,*forms_(P_,6)),('f','Painted figures with seven limbs','not all in a row','1 in 3','88 of 261',1/3,15,5,*forms_(P_,7)),('f','Painted figures with eight limbs','not all in a row','1 in 2','61 of 123',17/33,12,6,*forms_(P_,8))]
sys.path.insert(0,'work')
S=pd.read_pickle('work/strung0.pkl') if os.path.exists('work/strung0.pkl') else None
if S is not None: R.append(('f','Five pieces on a string','the crossing in the middle','1 in 3','237 of 721',1/3,15,5,list(S[S.mid].id),list(S[~S.mid].id)))
M=pd.read_pickle('deep/ships/m_both.pkl').drop_duplicates('id');M=M[(M.steady<.045)&M.n.between(4,11)&(M.rough<1.35)&(M.holes<=2)&~M.id.isin(AVOID)]
R.append(('s','Ships','an even number of strokes','1 in 2','735 of 1\u2009409',.5,12,6,list(M[M.n%2==0].id),list(M[M.n%2==1].id)))
R.append(('h','Held: it does not.'))
sh=W_[W_.mclass=='bronze_age_ship'];go=W_[W_.mclass=='caprid']
R+=[('f','Ships with seven limbs','not all in a row','1 in 3','10 of 146',1/3,15,1,*forms_(sh,7)),('f','Goats with seven limbs','not all in a row','1 in 3','47 of 319',1/3,21,3,*forms_(go,7))]
q=HR.q[HR.q.n>3];R.append(('r','Rings in rings, four or more','one in another and side by side at once','5 in 6','10 of 119',99/119,12,1,list(q[q.kind=='both'].id),list(q[(q.kind!='both')&(q.n<9)].id)))
T=pd.read_pickle('deep/people/both.pkl').drop_duplicates('id');T=T[~T.na&(T.rough<1.3)&(T.holes<=1)&~T.id.isin(AVOID)&T.solid.fillna(False)];R.append(('f','People','both arms at one height','3 in 10','848 of 1\u2009416',.3,20,12,list(T[T.near].id),list(T[~T.near].id)))
G=pd.read_pickle('deep/goats/both.pkl');G=G[(G.rough<1.3)&~G.id.isin(AVOID)];G=G[G.solid.fillna(False)];R.append(('f','Goats','looking right','1 in 2','1\u2009035 of 1\u2009707',.5,20,12,list(G[G.side>0].id),list(G[G.side<0].id)))
if __name__=='__main__':
    H=178;fig=page(141,H);ax=canvas(fig);nh=sum(x[0]=='h' for x in R);nr=len(R)-nh;hh=6.4;rh=(H-nh*hh)/nr;y=H;log=[]
    for x in R:
        if x[0]=='h': y-=hh;ax.text(0,y+1.6,x[1],fontsize=11.5,style='italic',va='baseline');continue
        _,a,b,cnt,fnd,c,n,k,B,N=x;y-=rh;ax.text(0,y+rh-3.9,f'{a}. Black: {b}.',fontsize=9.6,va='baseline');ax.text(141,y+rh-3.9,f'{cnt}, found {fnd}',fontsize=9.6,va='baseline',ha='right')
        rr=np.random.default_rng([SD,len(a),n]);I=list(rr.choice(sorted(B),k,replace=False))+list(rr.choice(sorted(N),n-k,replace=False));I=[ALT.get(f'{a}|{j}',i) for j,i in enumerate(I)];cw=141/n;ih=rh-6.4;yc=y+.9+ih/2
        for j,i in enumerate(I):
            col=INK if j<k else LG;xc=(j+.5)*cw
            if x[0]=='r':
                t=next(q[q.id==i].itertuples());s=min(cw*.86,ih);ax.add_patch(PathPatch(compound([p*s+np.array([xc,yc]) for p in HR.cut(t)]),facecolor=col,edgecolor=col,lw=.1))
            else:
                P=outline(i);X=np.vstack(P);w,h=np.ptp(X,0);s=min(cw*.88/w,ih/h);soft(ax,i,xc-((X.min(0)+X.max(0))/2*s)[0],yc-((X.min(0)+X.max(0))/2*s)[1],s,col)
        ax.plot([141*c]*2,[y+.1,y+ih+1.7],color='white',lw=2.6,zorder=8);ax.plot([141*c]*2,[y+.1,y+ih+1.7],color=INK,lw=.8,zorder=9);log.append((a,n,k,[str(i)[-22:] for i in I]))
        if '--id' in __import__('os').environ.get('IDS',''):
            for j in range(n): ax.text((j+.5)*cw,y+.2,str(j),fontsize=5,color='red',zorder=9)
    fig.savefig('work/figs/ratios.pdf');fig.savefig('work/figs/ratios.png',dpi=170)
    for l in log: print(l[0],l[1],l[2],l[3])
