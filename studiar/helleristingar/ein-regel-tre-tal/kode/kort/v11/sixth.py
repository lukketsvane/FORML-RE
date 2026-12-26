"""What comes after the plan. 162 people from rock with six limbs, upright and with no joint in doubt. A head, two arms and two legs are the plan; the sixth limb is black. Sorted by where it sits."""
import sys;sys.path[:0]=['work','v11']
import odd
from odd import *
sys.path.insert(0,'work')
from deep import also_atlas
from scipy.optimize import linear_sum_assignment
G=pd.read_pickle('deep/people/both.pkl');S6=G[(G.k==6)&G.clear].copy();S6['on']=S6.e0part.replace({'armL':'arm','armR':'arm','legL':'leg','legR':'leg'})
def extra(r):
    """which of the limbs read here is the sixth: the free ends are laid over each other"""
    P,T=limbs(r.id);a=np.array([l[-1] for l in r.lines])*[1,-1];t=np.array([p[-1] for _,p,_ in T]);n=lambda x:(x-x.mean(0))/np.sqrt(((x-x.mean(0))**2).sum()/len(x));C=((n(a)[:,None]-n(t)[None])**2).sum(-1);i,j=linear_sum_assignment(C);return int(dict(zip(i,j))[int(r.e0)]),float(C[i,j].sum())
if __name__=='__main__':
    also_atlas()
    X=[(r.id,r.on,*extra(r)) for r in S6.itertuples()];pickle.dump(odd._C,open(odd.CACHE,'wb'));X=pd.DataFrame(X,columns=['id','on','j','miss']);print(X.on.value_counts().to_dict(),'badly laid',int((X.miss>.05).sum()),X.miss.max().round(3))
    S6=S6.drop(columns='j').merge(X[['id','j','miss']],on='id');n=14;W0=141.;cw=W0/n;ch=12.6;HEAD=6.6;SEP=2.6;J=[('head','On the head'),('arm','On an arm'),('trunk','On the body'),('leg','On a leg')];rows=lambda q:-(-len(q)//n);H0=sum(rows(S6[S6.on==a])*ch+HEAD for a,_ in J)+3*SEP+.5;fig=page(W0,H0);ax=canvas(fig);y=H0;print('page',H0)
    for a,t in J:
        q=S6[S6.on==a].sort_values('e0at' if a!='trunk' else 'e0at');ax.text(0,y-.6,t,fontsize=12.5,va='top',style='italic');ax.text(W0,y-.8,str(len(q)),fontsize=12.5,va='top',ha='right');y-=HEAD
        for i,r in enumerate(q.itertuples()): put(ax,r.id,(r.j,),(i%n+.5)*cw,y-(i//n+.5)*ch,cw*.86,ch*.9)
        y-=rows(q)*ch+SEP
    save(fig,'sixth',130)
