"""Recut figures at Aspeberget: older cuts grey, what was added later black."""
import sys,json;sys.path.insert(0,'work')
from draw import *
from draw import compound
R=json.load(open('work/rework.json'))
def recut(ax,i,x,y,size,old='#b4b4b4',new=INK,flip=True,byheight=None):
    r=R[i];O=[np.array(p,float) for p in r['old']];N=[np.array(p,float) for p in r['new']];X=np.vstack(O+N);lo,hi=X.min(0),X.max(0);c=(lo+hi)/2;w=(hi-lo).max();s=size/w;g=np.array([1,-1 if flip else 1])
    q=lambda P:compound([(p-c)*g*s+[x,y] for p in P if len(p)>2])
    ax.add_patch(PathPatch(q(N),facecolor=new,edgecolor='none',lw=0,zorder=3));ax.add_patch(PathPatch(q(O),facecolor=old,edgecolor=old,lw=.35,zorder=4));return w*r['cm']
if __name__=='__main__':
    n=8;s=21;fig=page(n*(s+2),3*(s+5));ax=canvas(fig)
    for i in range(24):
        x=(i%n+.5)*(s+2);y=(3-i//n-.5)*(s+5)-1;w=recut(ax,i,x,y,s);ax.text(x-s/2,y+s/2+1,f'{i}: {R[i]["label"]}  {w:.0f} cm',fontsize=5,color='#c00000')
    fig.savefig('work/recut_sheet.png',dpi=150)
