"""The fleet: ships in the order of their strokes, fewest first, turned level, drawn the larger the more strokes they have. One page, and a spread of two."""
import sys;sys.path.insert(0,'deep/ships')
from lay import *
import matplotlib.pyplot as plt
also_atlas();I=pd.read_pickle('deep/ships/order.pkl');t=pd.read_pickle('deep/ships/t0.pkl').set_index('id')
G3=[1,18,19,22,23,36,37,52,55,80,86,87,94];G4=[110,118,119,123,131,138,140,149,150,151,153,155,160,163]
BAD={168,182,183,188,227,233,234,248,249,250,253,255,265,279,306,313,315,316,323,326,327,330,336,337,338,349,351,352,353,361,409,412,422,429,424,438,442,448,464,472,494,495,496,501,508,516,524,536,575,583,588,603,611,629,642,647,652,669,698,716,780,806,826,828,833,195,197,199,240}|set(int(x) for x in open('deep/ships/bad.txt').read().split())
def fine(j):
    f=I[j];n=T[f]['n']
    if f in AVOID or j in BAD: return False
    if n==3: return j in G3
    if n==4: return j in G4
    return abs(n-t.comb[f])<=(1 if n==5 else max(1,.3*n))
J=[j for j in range(len(I)) if fine(j)];S={}
def shape(j):
    if j not in S: P,h,w=level(I[j]);S[j]=(P,h)
    return S[j]
def rows(J,W,s,gx,gy):
    """rows of ships: (j, x, length), height of each row. A number goes in front of the first ship with that many strokes"""
    R=[];r=[];x=0;last=None
    for j in J:
        n=T[I[j]]['n'];P,h=shape(j);l=s*(n/8)**.5;l=min(l,.62*l/h) if h>.62 else l;a=0
        if n!=last: a=4.6 if n<10 else 6.0
        if x+a+l>W and r: R.append(r);r=[];x=0
        r.append((j,x+a,l,n if n!=last else None,x));x+=a+l+gx;last=n
    R.append(r);return R
def lay(ax,J,W,H,gx=1.7,gy=1.5,top=0):
    lo,hi=4.,40.
    def tall(R): return [max(max(l*shape(j)[1] for j,_,l,_,_ in r),2.6) for r in R]
    best=None
    for gx in np.arange(1.2,3.,.1):   # the space between ships is tried until the last row is full
        lo,hi=4.,40.
        for _ in range(24):
            s=(lo+hi)/2;R=rows(J,W,s,gx,gy);hh=sum(tall(R))+gy*(len(R)-1);(lo,hi)=(s,hi) if hh<=H else (lo,s)
        R=rows(J,W,lo,gx,gy);e=(R[-1][-1][1]+R[-1][-1][2])/W;v=min(e,.9)*4+lo/10
        if best is None or v>best[0]: best=(v,gx,lo)
    _,gx,lo=best;R=rows(J,W,lo,gx,gy);h=tall(R);g=(H-sum(h))/max(1,len(R)-1);y=H
    for i,(r,hh) in enumerate(zip(R,h)):
        y-=hh;end=r[-1][1]+r[-1][2];f=(W-end)/max(1,len(r)-1) if (i<len(R)-1 or end>.8*W) else 0
        for k,(j,x,l,n,x0) in enumerate(r):
            put(ax,shape(j)[0],x+f*k,y,l)
            if n: ax.text(x0+f*k,y-.35,str(n),fontsize=9,va='baseline',ha='left')
        y-=g
    print(len(J),'ships, longest side of one with eight strokes',round(lo,1),'mm, rows',len(R))
def one(J,name):
    fig=page(141,178);ax=canvas(fig);sub=canvas(fig);lay(ax,J,140.4,177);ax.set_xlim(-.3,140.7);ax.set_ylim(-.5,177.5);fig.savefig(f'deep/ships/figs/{name}.pdf');fig.savefig(f'deep/ships/figs/{name}.png',dpi=150);plt.close(fig)
if __name__=='__main__':
    print(len(J),pd.Series([T[I[j]]['n'] for j in J]).value_counts().sort_index().to_dict())
    one(J[::2],'fleet')
    m=[j for j in J if T[I[j]]['n']<=8];one(m,'fleet_left');one([j for j in J if T[I[j]]['n']>8],'fleet_right')
