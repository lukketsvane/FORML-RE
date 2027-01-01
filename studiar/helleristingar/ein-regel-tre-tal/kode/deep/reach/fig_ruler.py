"""The four ways to be alike on one ruler, from the next stroke to the other side of the earth: of a hundred pairs so many are alike. Grey is what strangers share, black what nearness adds.
Numbers from out{h}.json (test.py) or outboth.json (both.py). python deep/reach/fig_ruler.py both [seed]"""
from lib import *
import json
import matplotlib.pyplot as plt
ROWS=['the next stroke','two strokes on','three strokes on','on one sheet','on another sheet\nfrom the same place','to 100 km','100 to 400 km','400 to 1\u2009000 km','farther']
NAMES=('By hand','By eye','By heart','By itself');WHAT=('two strokes\nof a ship:\nhow high','two of a kind:\nthe look','any two:\nwhat they\nshow','two people:\nthe form');GREY='#cfcfcf'
def columns(o):
    """the four columns, and what strangers share in each"""
    n=float('nan');V=[o['steps'][:3]+o['two'][:5]+[n],[n]*3+o['look'][:6],[n]*3+o['what'][:6],[n]*3+o['few'][:6]];return [np.array(v,float) for v in V],[np.nanmean(o['two'][1:5]),o['look'][5],o['what'][5],o['few'][5]]
def goats(h,seed):
    """for every step a pair of goats that far apart, both clear and with one form"""
    d=pd.read_pickle('deep/reach/d.pkl') if h=='both' else table(int(h));d=d[d.clear&d.solid&d.row&d.k.between(6,8)&d.mclass.str.startswith('caprid')&~d.id.isin(AVOID)].reset_index(drop=True);r=np.random.default_rng(seed);la,lo=d.lat.to_numpy(),d.lon.to_numpy();P=[]
    for t in range(6):
        for _ in range(20000):
            i=r.integers(len(d));D=km(la[i],lo[i],la,lo);same=(d.rock==d.rock[i]).to_numpy();b=np.where(same,0,np.digitize(D,EDGES[:-1])+1);j=np.flatnonzero((b==t)&(d.k==d.k[i]).to_numpy()&(np.arange(len(d))!=i)&~d.id.isin([x for p in P for x in p]).to_numpy())
            if len(j): j=r.choice(j);P.append((d.id[i],d.id[j]));print(ROWS[3+t].replace('\n',' '),d.id[i],d.country[i],'|',d.id[j],d.country[j],round(D[j]),'km');break
    return P
def bars(ax,V,F,X,top,st,h,cw,on=(0,1,2,3),pale='#ececec'):
    """battleships: the width is the share of a hundred pairs"""
    for q,(x,v,f) in enumerate(zip(X,V,F)):
        for n,y in enumerate(st):
            if not np.isfinite(v[n]): continue
            yy=top-y-h;g=min(v[n],f)*cw;w=v[n]*cw;a,b=(INK,GREY) if q in on else (pale,pale)
            ax.add_patch(plt.Rectangle((x-w/2,yy),w,h+.03,color=a,lw=0,zorder=3));ax.add_patch(plt.Rectangle((x-g/2,yy),g,h+.03,color=b,lw=0,zorder=3.2))
def ship(ax,x,yy,w,pairs):
    """one ship from Överby, three times, the two strokes that are compared in black"""
    sys.path.insert(0,'deep/rocks');from edges import ink,level,put
    q=pd.read_parquet('deep/rocks/_g.parquet');r=[r for r in q.itertuples() if r.id.endswith('shfa-110863-c157')][0];X=level(r);v=np.vstack(X);c=w/np.ptp(v[:,0]);S=sorted(ink('c157',X),key=lambda p:p[:,0].mean());h=np.ptp(v[:,1])*c
    for y,on in zip(yy,pairs):
        put(ax,X,x,y-h/2,c,'#b4b4b4')
        for i in on: put(ax,[S[i]],x,y-h/2,c,INK)
def draw(o,out,P):
    also_atlas();W,H=141,177;fig=page(W,H);ax=canvas(fig);V,F=columns(o);h=14.6;gap=3.2;st=[0,h,2*h]+[3*h+gap+h*j for j in range(6)];top=10*h+2*gap+.6;cw=27.;X=[69.5,90.5,110.6,131.2]
    for x,a,b in zip(X,NAMES,WHAT):
        ax.text(x,H-3.4,a,ha='center',va='center',fontsize=13,style='italic');ax.text(x,H-7.6,b,ha='center',va='top',fontsize=9.4,linespacing=1.04,color='#444444')
    bars(ax,V,F,X,top,st,h,cw)
    for n,(l,y) in enumerate(zip(ROWS,st)):
        yy=top-y-h/2;ax.text(0,yy,l,ha='left',va='center',fontsize=9.8,linespacing=1.03)
        for q,(x,v,f) in enumerate(zip(X,V,F)):
            if np.isfinite(v[n]): ax.text(x,yy,'%d'%round(100*v[n]),ha='center',va='center',fontsize=9.8,zorder=5)
    y=top-9*h-2*gap-h/2;w=o['few'][6]*cw;ax.text(0,y,'by the count alone',ha='left',va='center',fontsize=9.8);ax.add_patch(plt.Rectangle((X[3]-w/2+.2,y-h/2),w-.4,h-.3,fill=False,edgecolor=INK,lw=.7,zorder=3));ax.text(X[3],y,'%d'%round(100*o['few'][6]),ha='center',va='center',fontsize=9.8)
    for n,(a,b) in enumerate(P,3):
        yy=top-st[n]-h/2
        for i,x in ((a,38.2),(b,52.2)): q=np.ptp(np.vstack(outline(i)),0);soft(ax,i,x,yy,min(12.4/q[0],10.8/q[1]))
    ship(ax,31.7,[top-st[n]-h/2 for n in range(3)],27,[(4,5),(4,6),(4,7)]);fig.savefig(out+'.pdf');fig.savefig(out+'.png',dpi=130);plt.close(fig)
if __name__=='__main__':
    h=sys.argv[1];o=json.load(open(f'deep/reach/out{h}.json'));draw(o,'deep/reach/figs/ruler'+('' if h=='both' else h),goats(h,int(sys.argv[2]) if len(sys.argv)>2 else 13))
