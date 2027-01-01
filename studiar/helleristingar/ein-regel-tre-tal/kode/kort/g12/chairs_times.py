"""A hundred chairs from each time, by lot, in the same shares as all of them. Black: two limbs, one line without a joint. Grey: three and more, the fewest at the foot. Both sets, eight museums.
usage: chairs_times.py [seed] -> g12/new/chairs_times.pdf"""
import re,sys,os,pickle;ARG=sys.argv[1:];sys.argv=sys.argv[:1];sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
import cv2
from draw import *
import pandas as pd
from chairs import silhouette,SRC
T=[('before 1700',0,1700),('1700–1899',1700,1900),('1900–24',1900,1925),('1925–39',1925,1940),('1940–59',1940,1960),('1960–74',1960,1975),('1975 on',1975,2100)]   # chosen when all was open; every five years by themselves show the same two waves (g12/chairs_waves.py)
def crowd():
    t=open('FORML-RE/traktat/ressurssider/stolen-i-profil.html',encoding='utf8').read();rec={}
    for m in re.finditer(r'\[(-?\d{3,4}|null),"(M[^"]*)","(https?://[^"]*)","((?:[^"\\]|\\.)*)",([^\]]*)\]',t):
        y,p,u,n,_=m.groups();i=re.search(r'(NMK\.[\d.]+\w*|O\d+|OK-[\w.-]+)',u);rec[i.group(1) if i else u]=None if y=='null' else int(y)
    C=pd.read_parquet('work/o_chairs_open.parquet');C['year']=[rec.get(str(i)) for i in C.id];C['k']=C.k_t33;C['set']=1;C['key']='c'+C.id.astype(str)
    N=pd.read_pickle('work/chairs9.pkl');N['year']=N.y0;N['set']=2;N['key']=N.museum+'_'+N.id.astype(str);D=pd.concat([C,N])[['set','key','year','k']];D=D[D.year.notna()&(D.k>=2)].reset_index(drop=True);D['year']=D.year.astype(int);D['k']=D.k.astype(int);return D
def outline(key,px=260):
    b=silhouette(f'{SRC}/objekt_{key[1:]}_nn.png')[0].astype(np.uint8) if key[0]=='c' and '_' not in key else (cv2.imread(f'ext/museum/cut/{key}.png',0)<128).astype(np.uint8)
    y,x=np.nonzero(b);b=b[y.min():y.max()+1,x.min():x.max()+1];z=px/max(b.shape);b=(cv2.resize(b*255,None,fx=z,fy=z,interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_LINEAR)>127).astype(np.uint8)
    c,_=cv2.findContours(np.pad(b,4),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [np.c_[q[:,0,0],-q[:,0,1]].astype(float) for q in (cv2.approxPolyDP(q,.6,True) for q in c if len(q)>10) if len(q)>2]
def put(ax,C,x,y,w,h,color):
    X=np.vstack(C);lo,hi=X.min(0),X.max(0);z=min(w/(hi-lo)[0],h/(hi-lo)[1]);z=min(z,1.45*np.sqrt(w*h*.42/abs(sum(.5*np.sum(c[:,0]*np.roll(c[:,1],-1)-np.roll(c[:,0],-1)*c[:,1]) for c in C[:1]))));m=np.array([(lo[0]+hi[0])/2,lo[1]]);V=[];K=[]
    for c in C: p=(c-m)*z+[x,y];V.append(np.r_[p,p[:1]]);K+=[Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(np.vstack(V),K),facecolor=color,edgecolor='none',zorder=3))
def shares(q,n=100):
    s=q.k.clip(upper=6).value_counts(normalize=True).reindex(range(2,7)).fillna(0)*n;f=np.floor(s).astype(int);r=(s-f).sort_values(ascending=False).index[:n-f.sum()];f[r]+=1;return f
if __name__=='__main__':
    D=crowd();print(len(D),D.groupby('set').size().to_dict());seed=int(ARG[0]) if ARG else 2;rng=np.random.default_rng(seed);W=141.;H=189.;fig=page(W,H);ax=canvas(fig);n=len(T);gap=2.6;cw=(W-gap*(n-1))/n;a=4;rows=25;foot=11.5;rh=(H-foot-6.)/rows
    for j,(name,lo,hi) in enumerate(T):
        q=D[(D.year>=lo)&(D.year<hi)];s=shares(q);L=[]
        for k in range(2,7): z=q[q.k.clip(upper=6)==k];z=z.iloc[rng.permutation(len(z))[:s[k]]].sort_values(['year','key']);L+=[(k,x) for x in z.key]
        assert len(L)==100;x0=j*(cw+gap)
        for i,(k,key) in enumerate(L): r,c=divmod(i,a);put(ax,outline(key),x0+(c+.5)*cw/a,foot+r*rh,cw/a-.35,rh-.9,INK if k==2 else '#a3a3a3')
        ax.text(x0+cw/2,H-1.,name,fontsize=10,ha='center',va='top');ax.text(x0+cw/2,foot-3.2,str(s[2]),fontsize=12.5,ha='center',va='top');print(name,len(q),q.groupby('set').size().to_dict(),s.to_dict(),'two of 100 %.1f'%(100*(q.k==2).mean()))
    fig.savefig('g12/new/chairs_times.pdf');fig.savefig('g12/look/chairs_times.png',dpi=140);print(os.path.getsize('g12/new/chairs_times.pdf')//1000,'kB')
