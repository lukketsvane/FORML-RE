"""Every human figure in the database that has six limbs, one block for each continent, sorted by form. The hairline stands where the count puts it."""
import sys;sys.path.insert(0,'work')
import cv2
from base import *;from draw import *
def light(fid,tol=.006,least=.0004):
    """outline with few points, for a figure drawn very small"""
    o=[]
    for p in outline(fid):
        q=cv2.approxPolyDP((p*4096).astype(np.int32)[:,None],tol*4096,True)[:,0]/4096.
        if len(q)>=3 and abs(area(q))>least: o.append(q)
    return o or outline(fid)
def solid(P):
    """the silhouette as the program reads it: outlines filled, holes closed"""
    V=[];C=[]
    for p in P:
        if area(p)<0: p=p[::-1]
        V.append(np.r_[p,p[:1]]);C+=[Path.MOVETO]+[Path.LINETO]*(len(p)-1)+[Path.CLOSEPOLY]
    return Path(np.vstack(V),C)
def tiny(ax,fid,x,y,w,h,color,z=3):
    P=light(fid);X=np.vstack(P);lo,hi=X.min(0),X.max(0);s=min(w/(hi-lo)[0],h/(hi-lo)[1]);c=(lo+hi)/2;ax.add_patch(PathPatch(solid([(p-c)*s+[x,y] for p in P]),facecolor=color,edgecolor='none',zorder=z))
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet');E=D[usable(D)&~D.dup&(D.mclass=='anthropomorph')&(D.k_t33==6)];F=forms(6,True);one,three=F[int(np.argmax(LAW[6]))],F[int(np.argmin(LAW[6]))]
    CO=['Africa','Asia','Oceania','Europe','N America','S America'];NM=dict(zip(CO,['Africa','Asia','Oceania','Europe','North America','South America']));R=dict(zip(CO,(13,10,3,3,1,1)));W=141;ch=4.6;gap=4.7;top=14.6
    H=top+sum(R.values())*ch+gap*len(CO)-1;fig=page(W,H);ax=canvas(fig);y=H-top;hair=W*6/7;n0=0
    for c in CO:
        q=E[E.continent==c].copy();q['g']=q.cub_t33.eq(three);A=q[~q.g].sample(frac=1,random_state=1);B=q[q.g].sample(frac=1,random_state=1);q=pd.concat([A,B]);n=len(q);r=R[c];cols=int(np.ceil(n/r));cw=W/cols;n0+=n
        ax.text(0,y+.6,f'{NM[c]}, {len(A)} of {n}',fontsize=8.8,va='bottom')
        for k in range(n):  # whole columns from the left; the last column may be short
            col,row=divmod(k,r);f=q.iloc[k];tiny(ax,f.id,(col+.5)*cw,y-(row+.5)*ch,cw*.93,ch*.93,'#111111' if not f.g else '#a3a3a3')
        y-=r*ch+gap
    ax.plot([hair,hair],[0,H-top+3.7],color=INK,lw=.45,zorder=5);icon(ax,one,hair-16,H-3.6,9,.9,kind=spine);icon(ax,three,(hair+W)/2,H-3.6,6.6,.9,color='#8a8a8a')
    ax.text(hair,H-top+4.1,'six in seven',fontsize=8.8,ha='center',va='bottom')
    fig.savefig('work/figs/people.pdf');fig.savefig('work/figs/people.png',dpi=200);print(n0,H,os.path.getsize('work/figs/people.pdf')//1000,'kB')
