"""Plans that repeat inside a city, counted once. Two plans are one design if they lie in one city, have the same reading, and their outlines, turned and mirrored to fit best, cover each other to at least 85 parts in 100 at the same size to within 12 in 100. usage: house_twins.py seen|sealed"""
import sys,os;sys.path.insert(0,'work')
import pickle,numpy as np,pandas as pd,cv2
from joblib import Parallel,delayed
N=96
def mask(q):
    q=q-q.mean(0);m=cv2.moments((q*100).astype(np.float32).reshape(-1,1,2));c=np.array([m['m10'],m['m01']])/m['m00']/100;q=q-c;a=np.sqrt(m['m00']/1e4);th=.5*np.arctan2(2*m['mu11'],m['mu20']-m['mu02']);R=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]]);p=q@R/a;o=[]
    for s in ((1,1),(-1,1),(1,-1),(-1,-1)):
        for t in (0,1):
            z=p*s;z=z[:,::-1] if t else z;im=np.zeros((N,N),np.uint8);cv2.fillPoly(im,[np.round((z/6+.5)*N*16).astype(np.int32)],1,cv2.LINE_8,4);o.append(im.astype(bool))
    return a*a,o
def city(c,g):
    XY={r['id']:np.asarray(r['xy'],float) for r in pickle.load(open(f'city/read/{c}.pkl','rb'))['read']};G=[];o={}
    for f in g.itertuples():
        a,M=mask(XY[f.id])
        for j,(a0,k0,m0,i0) in enumerate(G):
            if k0==f.k_t33 and abs(np.log(a/a0))<.12 and max((m&m0).sum()/(m|m0).sum() for m in M)>=.85: o[f.id]=i0;break
        else: G.append((a,f.k_t33,M[0],f.id));o[f.id]=f.id
    return c,o
def twins(A):
    q=pd.read_parquet(f'city/houses_{A}.parquet').reset_index(drop=True);R=dict(Parallel(3)(delayed(city)(c,g) for c,g in q.groupby('city')));q['design']=[c+str(R[c][i]) for c,i in zip(q.city,q.id)];return q
if __name__=='__main__':
    A=sys.argv[1];q=twins(A);n=q.groupby('design').size();print(A,len(q),'plans',len(n),'designs; the most repeated',n.sort_values(ascending=False).head(12).to_dict());q['twin']=q.duplicated('design')
    for u,g in q.groupby('use'):
        if len(g)>=20: print(f"  {u:10s} plans {len(g):4d} designs {(~g.twin).sum():4d} | clear {g.clear.sum():3d} designs {(g.clear&~g.twin).sum():3d}")
    q.to_parquet(f'city/twins_{A}.parquet')
