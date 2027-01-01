"""rings in rings and wheels of both halves, kept for the text and the pictures"""
import sys;sys.path.insert(0,'deep/rings')
from test import *
N,W=[],[]
for h in (0,1): a,b=run(h);N.append(a.assign(half=h));W.append(b.assign(half=h))
N,W=pd.concat(N,ignore_index=True),pd.concat(W,ignore_index=True);N.to_pickle('deep/rings/N_both.pkl');W.to_pickle('deep/rings/W_both.pkl')
print(N.assign(q=np.minimum(N.n,4)).groupby(['half','q','kind']).size().unstack(fill_value=0));print(W.groupby(['half','n']).size().unstack(fill_value=0))
a=N[N.n>=4];print('four or more',len(a),'on',a.rock.nunique(),'the count expects both',round(sum(orders(n)[2] for n in a.n),1))
