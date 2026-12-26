"""Every form a figure can have with four to sixteen limbs, 1,100 in all, in layers by how many mirrors it has. Black, a figure that has it with every joint clear; grey, a figure with a joint in doubt; a thin line, not found."""
import sys,json;sys.path.insert(0,'work')
from draw import *
from base import pd,usable
from core import forms,law
from mirrors import many
D=pd.read_parquet('work/D.parquet',columns=['i','id','k_t33','cub_t33','c1.0','share','media_type','mclass','dup','rough','holes']);A=D[usable(D)&~D.dup&D.k_t33.between(4,16)].copy();A['clear']=A['c1.0']==A.cub_t33;AVOID={59926,1011,99147,99188}
A['s']=10.*A.clear+3*A.share-2*A.rough.fillna(0)-.3*A.holes.fillna(0)-100*A.i.isin(AVOID);A=A.sort_values(['clear','s'],ascending=False);B=A.drop_duplicates(['k_t33','cub_t33']).set_index(['k_t33','cub_t33']);n=A.groupby(['k_t33','cub_t33']).size()
L=[(int(np.floor(many(c)+1e-9)),k,-p,c) for k in range(4,17) for c,p in zip(forms(k,True),law(k,cubic=True))];L.sort();N=A.k_t33.value_counts();T={}
thin=[];W,CW,CH=141,3.86,4.;PER=31;band=sorted({l[0] for l in L});H=sum(CH*-(-sum(l[0]==b for l in L)//PER)+1.5 for b in band)+1;fig=page(W,H);ax=canvas(fig);y=H-.5
for b in band:
    Q=[l for l in L if l[0]==b];h=CH*-(-len(Q)//PER);f=c1=0
    for i,(_,k,p,c) in enumerate(Q):
        x,yy=8.4+(i%PER+.5)*CW,y-(i//PER+.5)*CH
        if (k,c) in B.index: q=B.loc[(k,c)];f+=1;c1+=bool(q.clear);figure(ax,q.id,x,yy,3.75,color=INK if q.clear else '#969696')
        else: S=radial(c);X=np.vstack(S);m=(X.min(0)+X.max(0))/2;g=np.ptp(X,0).max();thin+=[(s-m)/g*3.5+[x,yy] for s in S]
    e=sum(1-np.exp(int(N[k])*np.log1p(p)) for _,k,p,c in Q);T[b]=dict(forms=len(Q),found=f,clear=c1,count=round(float(e),1))
    ax.text(0,y-CH/2,str(b),fontsize=11,va='center',fontweight='bold');ax.text(W,y-CH/2+.1,f'{f} of {len(Q)}',fontsize=7.6,ha='right',va='center');y-=h+.75;ax.plot([0,W],[y]*2,lw=.35,color='#c4c4c4' if b!=band[-1] else 'none');y-=.75
from matplotlib.collections import LineCollection;ax.add_collection(LineCollection(thin,colors='#b4b4b4',linewidths=.28,capstyle='round'));json.dump(T,open('work/atlas.json','w'));fig.savefig('work/figs/atlas.pdf');fig.savefig('work/figs/atlas.png',dpi=170);print('height',round(H,1),'figures',len(A),'found',sum(t['found'] for t in T.values()),'clear',sum(t['clear'] for t in T.values()),T)
