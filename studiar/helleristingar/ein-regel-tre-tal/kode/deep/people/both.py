"""the people of both halves together, read by the program alone: the numbers in the text"""
import sys,io,contextlib;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
sys.argv=['test.py','0']
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('deep/people/test.py').read());A=G.copy();P=raw(1,(5,6),4);G=P[(P.score>=7.5)&(P.tilt.abs()<45)].copy();G[['bL','bR']]=G.apply(hands,axis=1).to_numpy();G['near']=(G.bL-G.bR).abs()<20;G['na']=G.country=='NA'
    G['between']=[r.k==6 and (r.e0at<.12 or r.e0part[:3]=='leg') and not(r.e0part[:3]=='leg' and r.e0at>.25) and r.e0part not in('armL','armR','head') and r.e0y<min(0,r.e0by)+.02 and abs(r.e0ang)<60 for r in G.itertuples()]
G=pd.concat([A.assign(half=0),G.assign(half=1)],ignore_index=True);G.to_pickle('deep/people/both.pkl');rng=np.random.default_rng(0)
def rs(q): ix=list(q.groupby('rock').indices.values());return q.iloc[np.concatenate([ix[j] for j in rng.integers(len(ix),size=len(ix))])]
def st(g): e,n=g[~g.na],g[g.na];return np.array([e.near.mean(),chance(e),n.near.mean(),chance(n),e[e.k==6].between.mean(),n[n.k==6].between.mean(),np.corrcoef(e.bL,e.bR)[0,1],np.corrcoef(n.bL,n.bR)[0,1]])
s=st(G);b=np.percentile([st(rs(G)) for _ in range(300)],[2.5,97.5],axis=0);e,n=G[~G.na],G[G.na];print(len(e),'elsewhere on',e.rock.nunique(),'rocks;',len(n),'in Namibia on',n.rock.nunique(),'| six limbs',(e.k==6).sum(),(n.k==6).sum(),'between',e[e.k==6].between.sum(),n[n.k==6].between.sum())
for i,x in enumerate(['near else','by lot else','near NA','by lot NA','between else','between NA','r else','r NA']): print(f'{x:14s}{s[i]:.3f}',b[:,i].round(3))
m=((e.bL+e.bR)/2)[e.near];print('heights',len(m),np.histogram(m,np.arange(0,196,15))[0],'fullest band of 30',max(((m>=a)&(m<a+30)).mean() for a in range(0,180,5)).round(3))
N={'NA':'Namibia','PK':'Upper Indus','IN':'India','AM':'Armenia','SE':'Sweden','RU':'Russia','AU':'Australia'};G['place']=G.country.map(N).fillna('other');print(G.groupby('place').agg(n=('near','size'),near=('near','mean')).round(3));u=e[e.near].assign(m=m);u['place']=u.country.map(N).fillna('other');print(u.groupby('place').m.describe()[['count','25%','50%','75%']].round())
print('painted elsewhere',e[e.technique=='painting'].near.agg(['mean','size']).tolist());z=G[G.tilt.abs()<=5];print('upright',z.groupby('na').near.agg(['mean','size']))
