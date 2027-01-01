"""Sixty-six pairs of twins, each from two continents: black, side by side. The second of a pair may be mirrored."""
import sys;sys.path.insert(0,'work');sys.path.insert(0,'deep/twins')
from deep import *
import textwrap
P={'people':'6233-17494 10474-15886 1055-14345 67-7328 2594-10703 7343-8738 9279-13248 4367-15818 11834-18206 6165-12226 8823-11576 11692-14930 7396-17084 8720-12320 16599-18230 4651-8544 8693-12790 175-15349',
'animals':'9873-14786 6642-16891 6722-12436 11095-17606 10633-12551 285-8090 8199-9510 344-11521 8158-9509 8078-11071 8153-12581 6388-6684 12113-17094 9622-14658 3280-14665 553-5013 2015-2828 9092-17973 6547-6726 11668-14364 6651-7661 8111-9507 606-13052 7089-8093 5165-7909 757-9504 505-9621 10375-11755 763-8407 6703-9137 3264-12553 11589-12595 10299-11145 4199-6607 286-2752 1462-1788',
'ships':'513-8045 912-17190 8043-12052 5949-12065 413-14504 5499-8041','rest':'2236-14985 7351-11294 3896-17228 900-8393 5150-11293 16967-17366 9111-15013'}
def pairs_():
    d=pd.read_parquet('deep/twins/D0.parquet');o=pd.read_parquet('deep/twins/pairs0.parquet');m={(a,b):(bool(f),v,k) for a,b,f,v,k in o[['a','b','flip','v','km']].itertuples(index=False)};L=[]
    for k in ('ships','people','animals','rest'):
        for t in P[k].split(): a,b=map(int,t.split('-'));f,v,x=m[a,b];assert d.land[a]!=d.land[b] and d.half2[a]==0==d.half2[b];L.append((d.id[a],d.id[b],f,v,x,d.country[a],d.country[b],d.site[a],d.site[b],k))
    return L
if __name__=='__main__':
    also_atlas();L=pairs_();print(len(L),'median km',np.median([x[4] for x in L]),'likeness',np.quantile([x[3] for x in L],[0,.5,1]).round(2));L=L[:72]
    fig=page(141,178);ax=canvas(fig);y=178.
    def put(f,x,y,bw,bh,fl):
        q=np.vstack(outline(f));w,h=np.ptp(q,0);s=min(bw/w,bh/h);figure(ax,f,x,y,s,flip=fl)
    def size(f): q=np.vstack(outline(f));return np.ptp(q,0)
    for kind,nc,rh,bw,bh,up in (('ships',6,20.,20.6,8.2,True),('people',9,17.6,6.3,14.6,False),('animals',9,26.2,13.0,10.4,True),('rest',7,17.6,8.6,13.4,False)):
        q=[r for r in L if r[9]==kind];W=141/nc;assert len(q)%nc==0,(kind,len(q))
        for i,r in enumerate(q):
            x=(i%nc+.5)*W;c=y-(i//nc+.5)*rh
            if up:   # one above the other, half a millimetre and a little apart
                hh=[]
                for f in r[:2]: w,h=size(f);hh.append(h*min(bw/w,bh/h))
                T=sum(hh)+1.3;put(r[0],x,c+T/2-hh[0]/2,bw,bh,False);put(r[1],x,c-T/2+hh[1]/2,bw,bh,r[2])
            else:
                z=[size(f) for f in r[:2]];bh_=min(min(bh,bw*h/w) for w,h in z);bw_=max(w*bh_/h for w,h in z);T=2*bw_+.9;put(r[0],x-T/2+bw_/2,c,bw_,bh_,False);put(r[1],x+T/2-bw_/2,c,bw_,bh_,r[2]);continue
                ww=[]
                for f in r[:2]: w,h=size(f);ww.append(w*min(bw/w,bh/h))
                T=sum(ww)+.7;put(r[0],x-T/2+ww[0]/2,c,bw,bh,False);put(r[1],x+T/2-ww[1]/2,c,bw,bh,r[2])
        y-=rh*(len(q)//nc)
    print('left at the foot',round(y,1))
    fig.savefig('deep/twins/figs/twins.pdf');fig.savefig('deep/twins/figs/twins.png',dpi=150)
