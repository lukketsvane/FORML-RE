"""what every plate of the paper uses"""
import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from count import *                                                       # D (frame), code (n -> drawing), BAD
from read3 import read,mask
from matula import *
import pickle,collections,json,re
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
import matplotlib.font_manager as fm
from art import shape,tomask
W,TOT=pickle.load(open(S+'tal/steady_W.pkl','rb'))
FULL={}
for _p in range(3): FULL.update(pickle.load(open(S+f'tal/full_{_p}.pkl','rb'))[0])
I_=__import__('os').environ.get('FONT','/usr/share/fonts/opentype/inter')+'/';BL,ME,BO=[fm.FontProperties(fname=I_+f'InterDisplay-{w}.otf') for w in ('Black','Medium','Bold')];RD='#d8200f'
BY=collections.defaultdict(list)
for i,k in W.items(): BY[k].append(i)
def share(i): C,w,m=FULL[i];return C.get(m,0)/28
def sheet(ns,out,per=14,skip=()):
    """steadiest figures for some numbers"""
    f,ax=plt.subplots(len(ns),per,figsize=(per*1.6,len(ns)*1.8),facecolor='#fff',squeeze=False)
    for r,n in enumerate(ns):
        L=sorted([i for i in BY[code[n]] if i not in skip],key=lambda i:(-round(share(i)*8),bool(FULL[i][1]),-.12*(D.family[i] in('human','animal','vessel')),(i*2654435761)%2**32))[:per]
        for c in range(per):
            a=ax[r,c];a.axis('off')
            if c>=len(L): continue
            i=L[c];M=mask(i);ys,xs=np.nonzero(M);h=max(ys.max()-ys.min(),xs.max()-xs.min())/2+5;cy,cx=(ys.min()+ys.max())/2,(xs.min()+xs.max())/2;a.imshow(1-M*.62,cmap='gray',vmin=0,vmax=1,interpolation='nearest');a.set_xlim(cx-h,cx+h);a.set_ylim(cy+h,cy-h);a.set_title(f"{'#'+str(n)+'  ' if c==0 else ''}{i} {D.country[i]} {share(i):.2f}{'p' if D.technique[i]=='painting' else ''}",fontsize=7,loc='left',pad=2)
            Z=read(M)
            for z in Z['path']: z=np.asarray(z,float);a.plot(*(z-6).T,color='#ff2a10',lw=1.4)
            for u in Z['xy']:
                g=len(Z['A'][u]);hd=number(held(Z['A'],u))==n;a.plot(*(np.asarray(Z['xy'][u])-6),'o',ms=8 if hd else 4.6 if g>2 else 3.4,mfc='#40c0ff' if hd else '#fff' if g!=2 else '#ffd84a',mec='#d8200f',mew=.9)
    f.subplots_adjust(.003,.003,.997,.985,.04,.14);f.savefig(S+out,dpi=95);plt.close(f)
DD=pd.read_parquet(S+'work/D.parquet')                                      # all columns
