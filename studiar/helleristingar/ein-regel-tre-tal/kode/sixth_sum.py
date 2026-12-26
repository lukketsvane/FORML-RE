"""Where does the sixth limb land in real drawings? By equal chance one time in seven on the middle limb, which makes three pairs."""
import sys,json;sys.path.insert(0,'work')
import numpy as np,pandas as pd
from core import forms,law
R=pd.DataFrame(pd.read_pickle('work/o_sixth.pkl'),columns=['key','word','j','k','a','b','split','c10','c15']);R['open']=~R.c15
F6=forms(6,True);L6=law(6,cubic=True);pairs=F6[int(np.argmin(L6))];o={}
q=R[(R.k==5)];q=q.assign(three=q.b==pairs);rng=np.random.default_rng(0)
def rate(q,B=2000):
    g=q.groupby('word').three.agg(['sum','size']);w=g.to_numpy(float);b=[(lambda x:x[:,0].sum()/x[:,1].sum())(w[rng.integers(len(w),size=len(w))]) for _ in range(B)];return dict(n=int(len(q)),hit=int(q.three.sum()),share=float(q.three.mean()),lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)))
o['all']=rate(q);o['no joint in doubt after']=rate(q[q.c15]);o['cut 1.0']=rate(q[q.c10])
# more generally: how often each new form arises, against equal chance, for every form before
print(json.dumps(o,indent=1));json.dump(o,open('work/sixth.json','w'),indent=1)
