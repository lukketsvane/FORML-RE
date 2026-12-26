"""The same crowd, made by nobody: for every one of the 751 people a figure with as many limbs, thrown by the count, the first in the file for each number of limbs. Nothing picked."""
import sys;sys.path[:0]=['work','v11']
import coast
from coast import *
from matplotlib.collections import LineCollection
R=sum((pickle.load(open(f'work/thrown_{a}.pkl','rb')) for a in range(3)),[]);R=[r for r in R if r[1] is not None];LINES={};N=[]
for k in K:
    n=int((P.k==k).sum());z=[r for r in R if r[0]==k][:n];assert len(z)==n
    for j,r in enumerate(z): f=f't{k}.{j}';LINES[f]=[np.asarray(p,float) for p in r[2]];N.append((f,k,int(r[1])))
N=pd.DataFrame(N,columns=['id','k','pairs'])
def cell(ax,f,x,y,cw,ch,color,fill=.9):
    Z=LINES[f];X=np.vstack(Z);lo,hi=X.min(0),X.max(0);s=min(cw*fill*.93/(hi-lo)[0],ch*fill*.93/(hi-lo)[1]);o=(lo+hi)/2;L=s*(hi-lo).max()
    ax.add_collection(LineCollection([(p-o)*s+[x,y] for p in Z],colors=color,linewidths=max(.5,.062*L*72/25.4),capstyle='round',joinstyle='round',zorder=3))
coast.cell=cell
if __name__=='__main__':
    W=143.;LAB=7.;GAP=1.8;TOP=8.;BAND={6:58,7:34,8:27,9:21,10:17,11:15,12:14};H=TOP+sum(BAND.values())+GAP*(len(BAND)-1)+.6
    e=sum((1-ROW[k])*(N.k==k).sum() for k in K);print('not rows',int((N.pairs>2).sum()),'by the count',round(e,1),{k:(int((N[N.k==k].pairs==2).sum()),int((N[N.k==k].pairs>2).sum())) for k in K})
    for left,name in ((True,'coast_nobody'),):
        fig=page(W+LAB,H);ax=canvas(fig);X0=LAB if left else 0;Y=bands(ax,N,X0,H-TOP,W,BAND,GAP,.8,lw=1.1)
        print(name,'black',Y.pop('black'))
        for k,y in Y.items(): ax.text(X0-2 if left else X0+W+2,y,str(k),fontsize=11,ha='right' if left else 'left',va='center')
        ax.text(X0 if left else X0+W,H-1.,'751 made by nobody',fontsize=15,ha='left' if left else 'right',va='top');save(fig,name)
