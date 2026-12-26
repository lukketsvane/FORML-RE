import sys;sys.path[:0]=['v12/skill','work','v11'];sys.argv=sys.argv[:1]
import warnings;warnings.filterwarnings('ignore')
import pandas as pd
G=pd.read_pickle('deep/people/both.pkl');S6=G[(G.k==6)&G.clear].copy();print('the crowd',len(S6),'ids unique',S6.id.is_unique);print(S6.columns.tolist())
Q=pd.read_pickle('v11/Q.pkl');print(Q.columns.tolist());X=S6.merge(Q[['id','k','pairs','mclass','country','technique','source']],on='id',how='left',suffixes=('','_q'))
print('all in Q',X.pairs.notna().all() if 'pairs' in X else X.filter(like='pairs').notna().all().to_dict(),'k in Q',X.k_q.value_counts().to_dict() if 'k_q' in X else '')
p=[c for c in X if c.startswith('pairs')];print(p,{c:X[c].value_counts().to_dict() for c in p})
on=X.e0part.replace({'armL':'arm','armR':'arm','legL':'leg','legR':'leg'});pp=X['pairs_q'] if 'pairs_q' in X else X['pairs'];print(pd.crosstab(on,pp))
print('in S6 own column agrees:',(X['pairs']==X['pairs_q']).all() if 'pairs_q' in X else 'only one column')
