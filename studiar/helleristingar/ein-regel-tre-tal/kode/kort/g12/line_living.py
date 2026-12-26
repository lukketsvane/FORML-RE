"""The same question put to living things in outline (PhyloPic), where nobody hung the limbs on a line. An open question, read once after the tenth round was published. usage: line_living.py"""
import sys;sys.path[:0]=['work','v11','g12'];sys.argv=['x']
from half import *
from others import organism
from line_body import read
O=pd.read_parquet('work/o_organisms_open.parquet');O=O[(O.share>=.8)&O.k_t33.between(6,12)].reset_index(drop=True)
def one(key):
    try: r=read(organism(f'ext/phylopic/{key}.png'));return r['body']/r['limb']
    except Exception: return np.nan
if __name__=='__main__':
    O['B']=Parallel(4)(delayed(one)(k) for k in O.key);print(len(O),'living things, breadth missing in',int(O.B.isna().sum()));O=O[O.B.notna()].reset_index(drop=True);O['by']=O.key;O['k']=O.k_t33.astype(int);cl=O['c1.0']==O.cub_t33;an=O.set!='plant'
    def show(q,B=600):
        if len(q)<20: return f'{len(q):6d}  too few'
        q=q.reset_index(drop=True);f=fits(vec(q));_,b=draws(q,'by',B=B);return f"{len(q):6d}  held {100*f['held']:3.0f} of 100 ({lim(b.held)})   a fork weighs {f['one']:.2f} ({lim(b.one)})   body {q.B.quantile(.1):.1f} to {q.B.quantile(.9):.1f} times the limbs"
    J=[]
    for n,q in (('clear, all',O[cl]),('clear, animals',O[cl&an]),('with doubtful joints, all',O),('with doubtful joints, mammals',O[O.set.str.contains('mammal')]),('with doubtful joints, other animals',O[O.set=='animal']),('with doubtful joints, plants',O[~an])):
        t=np.minimum((q.groupby('k').B.rank(pct=True)*3-1e-9).astype(int),2);J+=[(f'{n}: {w}',q[t==j]) for j,w in enumerate(('slimmest third','middle','broadest third'))]
    J+=[(f'with doubtful joints, body {a} to {b} times',O[(O.B>a)&(O.B<=b)]) for a,b in zip([0,1.3,2,3,4.5,6],[1.3,2,3,4.5,6,1e9])]
    for (n,_),r in zip(J,Parallel(4)(delayed(show)(q) for _,q in J)): print(f'{n:56s}',r)
