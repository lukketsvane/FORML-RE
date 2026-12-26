"""Every figure there can be with four to twelve limbs: 82 forms on an opening, each with one real figure (black: clear; grey: a joint in doubt), and the one that has not been found."""
import sys,json;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from draw import *
from base import *
PICK=json.load(open('work/plate_pick.json'));D=pd.read_parquet('work/D.parquet',columns=['i','id','k_t33','cub_t33','c1.0']).set_index('i')
F=[(k,j,c) for k in range(4,13) for j,c in enumerate(forms(k,True))]
from pick import feats
first={(k,j) for k in range(4,13) for j,f in enumerate(feats(k,True)) if f[2]==min(feats(k,True)[:,2])};F.sort(key=lambda o:(o[0],(o[0],o[1]) not in first,o[1]))
W,H=141.,205.;N,R=5,9;cw,ch=W/N,H/R;SWAP=json.load(open('v11/table_fix.json')) if os.path.exists('v11/table_fix.json') else {}
def side(cells,name,left):
    fig=page(W+7,H);ax=canvas(fig);X0=7 if left else 0;kk=0
    for q,(k,j,c) in enumerate(cells):
        x=X0+(q%N+.5)*cw;y=H-(q//N)*ch;i=SWAP.get(f'{k}.{j}',PICK[f'{k}.{j}'])
        if k!=kk: ax.text(X0-1.6 if left and q%N==0 else x-cw/2+.2,y-.4,str(k),fontsize=13,va='top',ha='right' if left and q%N==0 else 'left');kk=k
        if i is None: ax.add_patch(plt.Rectangle((x-cw/2+2.2,y-ch+2.4),cw-4.4,ch-4.8,facecolor='none',edgecolor=INK,lw=.8));continue
        r=D.loc[i];assert r.k_t33==k and r.cub_t33==c;clear=r['c1.0']==c;P=outline(r.id);U=np.vstack(P);w,h=np.ptp(U,0);s=min((cw-6.5)/w,(ch-6.5)/h)
        t,cy=1.,y-ch/2-.8;B=np.array([x+cw/2-4.,y-3.2]);X=np.vstack([np.c_[np.interp(np.linspace(0,len(p),12*len(p)),range(len(p)+1),np.r_[p[:,0],p[0,0]]),np.interp(np.linspace(0,len(p),12*len(p)),range(len(p)+1),np.r_[p[:,1],p[0,1]])] for p in P])-(U.min(0)+U.max(0))/2   # the outline itself, close set
        while np.maximum(abs(X*s*t+[x-(1-t)*w*s/2,cy-(1-t)*h*s/2]-B)-2.6,0).max(1).min()<1. and t>.6: t-=.02      # a figure that comes near its sign is drawn a little smaller, from the same lower left corner
        if t<1: print('smaller',f'{k}.{j}',round(t,2))
        soft(ax,r.id,x-(1-t)*w*s/2,cy-(1-t)*h*s/2,s*t,color=INK if clear else '#9a9a9a')
        icon(ax,c,x+cw/2-4.,y-3.2,5.2,.55,color=MID)
        if '--id' in sys.argv: ax.text(x-cw/2+3.4,y-1.2,f'{k}.{j} {i}',fontsize=5,color='#c00000',va='top')
    fig.savefig(f'v11/figs/{name}_full.pdf');fig.savefig(f'v11/figs/{name}.png',dpi=110);__import__('subprocess').run([sys.executable,'g12/thin.py',f'v11/figs/{name}_full.pdf',f'v11/figs/{name}.pdf'],check=True)
if __name__=='__main__':
    a=[f for f in F if f[0]<12];b=[f for f in F if f[0]==12];b=[f for f in b if PICK[f'{f[0]}.{f[1]}'] is not None]+[f for f in b if PICK[f'{f[0]}.{f[1]}'] is None];print(len(a),len(b),[f'{k}.{j}' for k,j,c in F if PICK[f'{k}.{j}'] is None])
    side(a,'table_left',True);side(b,'table_right',False)
