import sys;sys.dont_write_bytecode=True
sys.path[:0]=['work','work']
from room_len import *
from base import *
D=pd.read_parquet('work/D.parquet');X=pickle.load(open('work/room_len.pkl','rb'));I=np.array(sorted(X));Q=D.iloc[I].copy();Q['pl']=Q.source.astype(str)+'|'+Q.site.astype(str);s=Q.source.astype(str)
sy=s.eq('armenia-syunik')
G={'ships':Q.mclass=='bronze_age_ship','goats':Q.mclass=='caprid','goats, Syunik':(Q.mclass=='caprid')&sy,'goats, elsewhere':(Q.mclass=='caprid')&~sy,'other four-legged':Q.mclass=='quadruped_other','painted':Q.technique=='painting','people':Q.mclass=='anthropomorph','all rock':Q.k_t33>0}
for n,m in G.items(): show(n,fit([X[i] for i in I[m.to_numpy()]],Q.pl[m],B=200 if n!='all rock' else 100))
