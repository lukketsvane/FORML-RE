"""Eight forms, eight numbers. Every form with six, seven and eight limbs, one person of each from every continent, by lot; how many people have it in all the catalogues, nothing set aside, and how many the count asks for. At the right the goats."""
import sys;sys.path[:0]=['work','v11']
from coast import *
from base import usable
from weight import CODE,IX
from fig_people import light as full
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 4
def pic(f):
    try: return light(f)
    except KeyError: return full(f,.004,.0002)
D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&D.k_t33.between(6,8)].copy();E['k']=E.k_t33.astype(int);E['f']=[IX[k][c] for c,k in zip(E.cub_t33,E.k)];m=E.mclass.str.replace(' ?','',regex=False);cont=Q.dropna(subset=['continent']).drop_duplicates('country').set_index('country').continent.to_dict();cont['CO']='S America';E['cont']=E.country.map(cont)
A,G=E[m.isin(['anthropomorph','hunter_warrior'])],E[m=='caprid'];CO=['Africa','Asia','Europe','Oceania','N America','S America'];print(sorted(set(cont.values())),len(A),len(G))
best=set(P.id)
OWN={(6,0):[30466,34216,33469,72488,314,80945],(6,1):[32515,51336,42262,72160,73068,32255],(7,0):[67476,51555,12922,72001,84306,80904],(7,1):[30204,53475,1225,71999,56034,214],(8,0):[70789,52757,20758,28821,56022,62724],(8,1):[32823,51285,7287,72040,215,22943],(8,2):[48062,39353,48804,28900,72699,243],(8,3):[79462,35522,71725,91352,0,80955]}   # chosen by eye, drawings that are clear and look like people
import coast
coast_L=coast._L
def draw(ax,f,x,y,cw,ch,fill=.86):
    Z=full(f,.004,.0002);X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=min(cw*fill/(hi-lo)[0],ch*fill/(hi-lo)[1]);o=(lo+hi)/2;ax.add_patch(PathPatch(solid([(p-o)*s+[x,y] for p in Z]),facecolor=INK,edgecolor='none',zorder=3))
if __name__=='__main__':
    W0=141.;TOP=13.;RH=20.2;GAP=2.6;rows=[(k,j) for k in (6,7,8) for j in np.argsort(-np.asarray(LAW[k]))];H0=TOP+8*RH+2*GAP+.5;fig=page(W0,H0);ax=canvas(fig);XF=17.;cw=12.6;XN=XF+6*cw+13;XG=W0-13.5;y=H0-TOP;o=[]
    for c,t in enumerate(CO):
        for a,u in enumerate({'N America':['America','North'],'S America':['America','South'],'Oceania':['Australia']}.get(t,[t])): ax.text(XF+(c+.5)*cw,H0-TOP+3.2+a*3.5,u,fontsize=9,ha='center',va='baseline')
    for x,t in ((XN,'People'),(XG,'Goats')): ax.text(x,H0-TOP+7.2,t,fontsize=12.5,ha='center',va='bottom');ax.text(x-1.2,H0-TOP+3.2,'found',fontsize=9,ha='right',va='baseline');ax.text(x+1.2,H0-TOP+3.2,'count',fontsize=9,ha='left',va='baseline',style='italic')
    kk=6
    for k,j in rows:
        if k!=kk: y-=GAP;ax.plot([0,W0],[y+GAP/2]*2,color='#9a9a9a',lw=.4);kk=k
        icon(ax,CODE[k][j],7.6,y-RH/2,12.5,1.5);q=A[(A.k==k)&(A.f==j)]
        for c,t in enumerate(CO):
            z=q[q.cont==t]
            f=z[z.i==OWN[(k,int(j))][c]]
            if len(f): draw(ax,f.iloc[0].id,XF+(c+.5)*cw,y-RH/2,cw,RH)
            else: print('none',k,j,t,len(z),z[z.i.between(71900,72000)].i.tolist())
        for x,B,col in ((XN,A,INK),(XG,G,'#6f6f6f')):
            n=int(((B.k==k)&(B.f==j)).sum());e=float(LAW[k][j])*(B.k==k).sum();ax.text(x-1.2,y-RH/2,f'{n:,}',fontsize=13.5,ha='right',va='center',color=col);ax.text(x+1.2,y-RH/2,f'{e:,.0f}',fontsize=13.5,ha='left',va='center',color=col,style='italic');o.append((k,int(j),n,round(e,1)))
        y-=RH
    print(o);save(fig,'eight',120)
