"""Twelve goats, sheep and their near kin as they are, all the outlines there are with six to twelve limbs; twelve carved goats with as many limbs, drawn by lot; twelve chairs with six limbs, drawn by lot. Light grey, the outline; dark grey, the middle line; black, the limbs that sit in pairs. A figure with two pairs has all its limbs on one line."""
import sys;sys.path.insert(0,'work')
import cv2
from draw import *
from base import pd,usable,np
from geom import raster
from others import organism
from final import TAU,S,SIZE
from skel2 import Tree,body
from form import canon
from fig_ruler import chair
from weight import PAIR,IX
KIN=r'^(?:Capra|Ovis|Rupicapra|Oreamnos|Ammotragus|Hemitragus|Pseudois|Ovibos|Budorcas|Capricornis|Naemorhedus|Nilgiritragus|Myotragus|Arabitragus)\b'
def medial(im):
    """middle line and outline of a bitmap, in one frame with y up and longest side 1"""
    t=Tree(body(im,2)[0]);t.prune(TAU*S,1.);a=np.pad(np.asarray(im)>0,12).astype(np.uint8);C=[z[:,0].astype(float) for z in cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)[0] if len(z)>24];X=np.vstack(C);lo,hi=X.min(0),X.max(0);c=(lo+hi)/2;w=(hi-lo).max();q=lambda X:(np.asarray(X,float)[:,:2]-c)/w*[1,-1]
    A={}
    for u,v,L,p in t.E.values(): A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u)
    return [(u,v,q(p)) for u,v,L,p in t.E.values()],[q(z) for z in C],A
def show(ax,im,x,y,s,want):
    E,P,A=medial(im);assert canon(A)==want,'read otherwise than in the table';two={v for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2 for v in A[u] if len(A[v])==1}
    ax.add_patch(PathPatch(compound([p*s+[x,y] for p in P]),facecolor='#d9d9d9',edgecolor='none',zorder=3))
    for u,v,e in E: e=e*s+[x,y];b=u in two or v in two;ax.plot(e[:,0],e[:,1],color=INK if b else '#8a8a8a',lw=2.1 if b else 1.25,solid_capstyle='round',solid_joinstyle='round',zorder=6 if b else 5)
    return len(two)//2
def photo(fid): return raster([c for q in paths()[fid][1:] for c in polys(q)],SIZE)
if __name__=='__main__':
    from geom import polys
    from draw import paths
    M=pd.read_parquet('work/o_organisms_open.parquet');M=M[(M.share>=.8)&M.set.str.contains('mammal')&M.k_t33.between(6,12)];Q=M[M.name.fillna('').str.contains(KIN,regex=True)].sort_values('k_t33');D=pd.read_parquet('work/D.parquet');S_=pd.read_csv('work/names/final.csv');G=D[usable(D)&~D.dup&(D.mclass=='caprid')&(D['c1.0']==D.cub_t33)&D.id.isin(set(S_[S_.stands].id))&~D.i.isin([78177,90974,86502,73605,88082,97295,50106,85956])];print(  # eight deer that the catalogue calls goats
        G.k_t33.value_counts().sort_index().to_dict(),Q.k_t33.tolist());sd=int(sys.argv[1]) if len(sys.argv)>1 else 1
    H=pd.concat([G[G.k_t33==k].sample(n,random_state=sd) for k,n in Q.k_t33.value_counts().sort_index().items()]);C=pd.read_parquet('work/o_chairs_open.parquet');C=C[(C.k_t33==6)&(C['c1.0']==C.cub_t33)].sample(12,random_state=sd)
    W,CW,RH=141,23.5,20.4;Ht=3*(2*RH+8.4)-1;fig=page(W,Ht);ax=canvas(fig);y=Ht;im=lambda P:raster([np.asarray(p,float)*[1,-1] for p in P],SIZE)
    for t,L in (('Goats, sheep and their kin',[(organism(f'ext/phylopic/{k}.png'),c) for k,c in zip(Q.key,Q.cub_t33)]),('Goats, sheep and ibexes on rock',[(photo(f),c) for f,c in zip(H.id,H.cub_t33)]),('Chairs',[(im(chair(i)),c) for i,c in zip(C.id,C.cub_t33)])):
        n=[]
        for i,(m,c) in enumerate(L): n.append(show(ax,m,CW*(i%6+.5),y-7.6-RH*(i//6+.5),18.6,c))
        ax.text(0,y-.4,t,fontsize=9.8,va='top');ax.text(W,y-.4,f'{sum(a==2 for a in n)} of 12 are rows',fontsize=9.8,va='top',ha='right',style='italic');y-=2*RH+8.4;print(t,n)
    fig.savefig('work/figs/alive.pdf');fig.savefig('work/figs/alive.png',dpi=150)
