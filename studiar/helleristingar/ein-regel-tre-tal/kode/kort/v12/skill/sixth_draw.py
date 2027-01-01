"""What comes after the plan. 162 people from rock with six limbs, upright and with no joint in doubt. A head, two arms and two legs are the plan; the sixth limb is black. Sorted by where it sits. A dot under a figure: it has three forks (26 of them).
usage: sixth_draw.py [out.pdf]"""
import sys;sys.path[:0]=['v12/skill','work','v11'];ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import odd
from odd import *
sys.path.insert(0,'work')
from deep import also_atlas
from scipy.optimize import linear_sum_assignment
from matplotlib.patches import Circle
OUT=ARG[0] if ARG else 'v12/skill/look/sixth_new.pdf'
NUMBER={'na-mallery1886-p159-m07':(-.125,-.16,-.05,-.1)}                              # where a printed 16 stands beside the figure; it is not drawn
G=pd.read_pickle('deep/people/both.pkl');S6=G[(G.k==6)&G.clear].copy();S6['on']=S6.e0part.replace({'armL':'arm','armR':'arm','legL':'leg','legR':'leg'})
def extra(r):
    """which of the limbs read here is the sixth: the free ends are laid over each other"""
    P,T=limbs(r.id);a=np.array([l[-1] for l in r.lines])*[1,-1];t=np.array([p[-1] for _,p,_ in T]);n=lambda x:(x-x.mean(0))/np.sqrt(((x-x.mean(0))**2).sum()/len(x));C=((n(a)[:,None]-n(t)[None])**2).sum(-1);i,j=linear_sum_assignment(C);return int(dict(zip(i,j))[int(r.e0)]),float(C[i,j].sum())
def plain(f):
    """the outline without a number printed beside it"""
    b=next((b for n,b in NUMBER.items() if f.endswith(n)),None)
    if b: P,*T=limbs(f);odd._C[f]=([p for p in P if not ((p.min(0)>=b[:2]).all() and (p.max(0)<=b[2:]).all())],*T)
def nforks(f):
    """forks of a figure counted on the limbs as they are drawn here: joints that two limbs come from"""
    J=[a for a,_,_ in limbs(f)[1]];return sum(J.count(a)==2 for a in set(J)),max(J.count(a) for a in set(J))
if __name__=='__main__':
    also_atlas();X=pd.DataFrame([(r.id,*extra(r)) for r in S6.itertuples()],columns=['id','j','miss']);S6=S6.drop(columns='j').merge(X,on='id')
    # three forks: by the table of forms, by Q.pkl, and counted again on the drawing
    N=S6.id.map(lambda f:nforks(f)[0]);TOP=S6.id.map(lambda f:nforks(f)[1]).max();q=S6.id.map(Q.set_index('id').pairs);print('162 people:',len(S6),'| three forks by the forms',int((S6.pairs>2).sum()),'| in Q.pkl',int(q.notna().sum()),'of them, with three forks',int((q>2).sum()),'| counted on the drawings',int((N==3).sum()),'at most',TOP,'limbs in a joint | the three agree',bool((N==S6.pairs).all() and (q.dropna()==S6.pairs[q.notna()]).all()))
    S6['three']=S6.pairs>2;assert len(S6)==162 and S6.three.sum()==26 and (N==S6.pairs).all();print(S6.groupby('on').three.agg(['size','sum']).to_dict())
    n=14;W0=141.;cw=W0/n;HEAD=6.4;SEP=2.4;FIG=10.8;R=.72;NEAR=.62;FAR=1.9;J=[('head','On the head'),('arm','On an arm'),('trunk','On the body'),('leg','On a leg')];rows=lambda q:-(-len(q)//n)
    dotted={a:S6[(S6.on==a)&S6.three].shape[0]>0 for a,_ in J};PITCH={a:FIG+NEAR+2*R+FAR if dotted[a] else FIG+1.1 for a,_ in J};LAST={a:FIG+NEAR+2*R+.3 if dotted[a] else FIG+.6 for a,_ in J}      # the dot is near the feet above it and far from the heads below
    tall=lambda a:(rows(S6[S6.on==a])-1)*PITCH[a]+LAST[a];H0=sum(tall(a)+HEAD for a,_ in J)+3*SEP;fig=page(W0,H0);ax=canvas(fig);y=H0;print('page',W0,round(H0,1),'rows',{a:round(PITCH[a],2) for a in PITCH});dots=0
    for a,t in J:
        q=S6[S6.on==a].sort_values('e0at');ax.text(0,y-.6,t,fontsize=12.5,va='top',style='italic');ax.text(W0,y-.8,str(len(q)),fontsize=12.5,va='top',ha='right');y-=HEAD
        if a=='arm': z=list(range(len(q)));z[-1],z[8]=z[8],z[-1];q=q.iloc[z]                                    # the last two are one painting that two people have copied, so one of them stands in the first row
        for i,r in enumerate(q.itertuples()):
            x,yt=(i%n+.5)*cw,y-(i//n)*PITCH[a];plain(r.id);P,T=limbs(r.id);Z=np.vstack(P);w,h=np.ptp(Z,0);s=min(cw*.86/w,FIG/h);put(ax,r.id,(r.j,),x,yt-FIG+h*s/2,cw*.86,FIG)       # all stand on one line
            if r.three: ax.add_patch(Circle((x,yt-FIG-NEAR-R),R,facecolor=INK,edgecolor='none',zorder=9));dots+=1
        y-=tall(a)+SEP
    print('dots',dots);assert dots==26;fig.savefig(OUT);fig.savefig('v12/skill/look/'+OUT.split('/')[-1].replace('.pdf','.png'),dpi=130);print(OUT,os.path.getsize(OUT)//1000,'kB')
