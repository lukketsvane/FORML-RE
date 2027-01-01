"""Eight forms, eight numbers. Six people from six continents, the form they share, and at once behind it how many people have it (found) and how many should (by the count). Then the goats, the same two.
As v11/eight.py, the same people and the same numbers; the form has moved from the far left to the head of its own numbers, and the numbers say what they are. usage: eight.py"""
import sys;sys.path[:0]=['work','v11']
from coast import *
from base import usable
from weight import CODE,IX
from fig_people import light as full
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,8)].copy();E['k']=E.k_t33.astype(int);E['f']=[IX[k][c] for c,k in zip(E.cub_t33,E.k)];m=E.mclass.str.replace(' ?','',regex=False);cont=Q.dropna(subset=['continent']).drop_duplicates('country').set_index('country').continent.to_dict();cont['CO']='S America';E['cont']=E.country.map(cont);E['cont']=E.cont.mask(E.country=='RU','Asia').mask(E.region.astype(str).str.contains('Karelia'),'Europe')
A,G=E[m.isin(['anthropomorph','hunter_warrior'])],E[m=='caprid'];CO=['Africa','Asia','Europe','Oceania','N America','S America']
OWN={(6,0):[30466,34216,33469,63271,314,80945],(6,1):[32515,86122,42262,72160,73068,32255],(7,0):[67476,51555,12922,72001,84306,80904],(7,1):[30204,53475,1225,71999,56034,214],(8,0):[70789,52757,20758,28821,56022,62724],(8,1):[32823,51285,7287,72040,215,22943],(8,2):[48062,39353,48804,28900,72699,243],(8,3):[79462,35522,71725,91352,0,0]}   # chosen by eye, drawings that are clear and look like people (0: none of one person alone)
GREY='#6f6f6f';NAME={6:'six limbs',7:'seven limbs',8:'eight limbs'}
def draw(ax,f,x,y,cw,ch,fill=.86):
    Z=full(f,.004,.0002);X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=min(cw*fill/(hi-lo)[0],ch*fill/(hi-lo)[1]);o=(lo+hi)/2;ax.add_patch(PathPatch(solid([(p-o)*s+[x,y] for p in Z]),facecolor=INK,edgecolor='none',zorder=3))
if __name__=='__main__':
    W0=141.;TOP=16.6;RH=20.2;GAP=2.8;rows=[(k,j) for k in (6,7,8) for j in np.argsort(-np.asarray(LAW[k]))];H0=TOP+8*RH+2*GAP+.5;fig=page(W0,H0);ax=canvas(fig);cw=12.35;XF=6*cw+10.4;HALF=1.4;XN=107.;XG=W0-9.2;y=H0-TOP;o=[];b0=H0-TOP+3.
    T=lambda x,y,t,**k: ax.text(x,y,t,va='baseline',**k)
    for c,t in enumerate(CO):
        for a,u in enumerate({'N America':['America','North'],'S America':['America','South'],'Oceania':['Australia']}.get(t,[t])): T((c+.5)*cw,b0+a*3.6,u,fontsize=9,ha='center')
    for x,t,col in ((XN,'People',INK),(XG,'Goats',GREY)): T(x,b0+8.4,t,fontsize=12.5,ha='center',color=col);T(x-HALF,b0,'found',fontsize=9.5,ha='right',color=col);T(x+HALF,b0,'count',fontsize=9.5,ha='left',style='italic',color=col);T(x+HALF,b0+3.6,'by the',fontsize=9.5,ha='left',style='italic',color=col)
    kk=0
    for k,j in rows:
        if k!=kk:
            if kk: y-=GAP;ax.plot([0,W0],[y+GAP/2]*2,color='#9a9a9a',lw=.4)
            T(XF,y-3.4,NAME[k],fontsize=9,ha='center',style='italic');kk=k
        icon(ax,CODE[k][j],XF,y-RH/2,13.2,1.7);q=A[(A.k==k)&(A.f==j)]
        for c,t in enumerate(CO):
            f=q[(q.cont==t)&(q.i==OWN[(k,int(j))][c])]
            if len(f): draw(ax,f.iloc[0].id,(c+.5)*cw,y-RH/2,cw,RH)
            else: print('none',k,j,t)
        for x,B,col in ((XN,A,INK),(XG,G,GREY)):
            n=int(((B.k==k)&(B.f==j)).sum());e=float(LAW[k][j])*(B.k==k).sum();ax.text(x-HALF,y-RH/2,f'{n:,}',fontsize=13.5,ha='right',va='center_baseline',color=col);ax.text(x+HALF,y-RH/2,f'{e:,.0f}',fontsize=13.5,ha='left',va='center_baseline',color=col,style='italic');o.append((k,int(j),n,round(e,1)))
        y-=RH
    R=fig.canvas.get_renderer();e=[t.get_window_extent(R).transformed(ax.transData.inverted()) for t in ax.texts];print('text runs from %.1f to %.1f of %.0f mm'%(min(b.x0 for b in e),max(b.x1 for b in e),W0))
    print(o);print('height %.1f mm'%H0);fig.savefig('g12/new/eight.pdf')
