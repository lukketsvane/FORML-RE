import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/people')
from deep import *;from bad6 import BAD
A=pd.read_csv('deep/people/all6.csv',index_col=0);bad=set(A.id.iloc[BAD]);P=pd.read_pickle('deep/people/half0.pkl');G=P[(P.k==6)&(P.score>=7.5)&(P.tilt.abs()<45)].copy();G['bad']=G.id.isin(bad);rng=np.random.default_rng(1);print('error',G.bad.mean(),G.groupby(G.country=='NA').bad.mean().round(2).to_dict())
def fix(r):
    """an arm that ends in a fork has its hand at the fork"""
    a={'aL':r.aL,'aR':r.aR}
    if r.e0part in('armL','armR') and r.e0at>.4:
        s=-1 if r.e0part=='armL' else 1;w=r.ways[r.e0part];b=w[0] if False else None
        line=r.ways[r.e0part];f=line[0];p=r.hip+r.trunk*(r.e0bx*r.n+r.e0by*r.v);q=p-line[0];g=float(np.degrees(np.arctan2(abs(q@r.n),-(q@r.v))));a['a'+r.e0part[-1]]=g if (q@r.n)*s>=0 else (-g if q@r.v<0 else 360-g)
    return pd.Series(a)
G[['bL','bR']]=G.apply(fix,axis=1).to_numpy()
def seat(r):
    p=r.e0part
    if p in('armL','armR'): return 'arm'
    if p=='head': return 'head'
    if p[:3]=='leg' and r.e0at>.25: return 'leg'
    if (r.e0at<.12 or p[:3]=='leg') and r.e0y<min(0,r.e0by)+.02 and abs(r.e0ang)<60: return 'between'
    return 'hip' if (r.e0at<.4 or p[:3]=='leg') else 'side'
G['seat']=G.apply(seat,axis=1);N={'NA':'Namibia','PK':'Upper Indus','IN':'India','AM':'Armenia','SE':'Sweden','RU':'Siberia','AU':'Australia'};G['place']=G.country.map(N).fillna('other')
G['d']=(G.bL-G.bR).abs();G['near']=G.d<20;G.to_pickle('deep/people/six0.pkl')
def ch(g): return (np.abs(g.bL.to_numpy()[:,None]-g.bR.to_numpy()[None])<20).mean()
for lab,H in (('all',G),('clean',G[~G.bad])):
    print('==',lab,len(H));t=pd.crosstab(H.place,H.seat);t['n']=t.sum(1);print(t)
    for na,g in H.groupby(H.country=='NA'):
        print('NA' if na else 'elsewhere',round(g.near.mean(),2),'chance',round(ch(g),2));print(g.groupby('seat').agg(near=('near','mean'),med=('d','median'),n=('d','size')).round(2).T.to_string())
    e=H[H.country!='NA'];mid=e[e.seat=='between'];hand=e[e.seat=='arm'];r=lambda g:g.near.mean();ix=[]
    def bt(g,B=600):
        q=list(g.groupby('rock').indices.values());return np.array([g.near.to_numpy()[np.concatenate([q[j] for j in rng.integers(len(q),size=len(q))])].mean() for _ in range(B)])
    print('between',len(mid),mid.rock.nunique(),r(mid),np.percentile(bt(mid),[2.5,97.5]).round(2),'arm',len(hand),r(hand),np.percentile(bt(hand),[2.5,97.5]).round(2),'diff',np.percentile(bt(mid)-bt(hand),[2.5,97.5]).round(2));print(e.pivot_table(index='place',columns='seat',values='near',aggfunc=['mean','size']).round(2).to_string())
    print('hand up/down of the holding arm', );h=H[H.seat=='arm'];hold=np.where(h.e0part=='armL',h.bL,h.bR);free=np.where(h.e0part=='armL',h.bR,h.bL);print(np.median(hold),np.median(free),(hold>free).mean(),h.e0part.value_counts().to_dict(),pd.crosstab(h.place,h.e0part).to_string())
