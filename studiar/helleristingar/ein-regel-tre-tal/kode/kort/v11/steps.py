"""How the line comes about. In every band the breadth that is still a row is cut in 7, 9, 11, 13 ... 19 equal boxes, one for each place a new limb can have.
In k of them the row stays a row (grey), in k-5 it is broken (pale). A line with strokes stands for the row; the new limb is black. The bands are those of the crowds, so the line is the same line."""
import sys;sys.path[:0]=['work','v11']
from coast import *
def places(n):
    """a row with n limbs drawn as a level line with n-2 strokes: for every one of its 2n-3 stretches, the drawing with one limb more, those that stay rows first"""
    m=n-2;x=np.arange(m)-(m-1)/2;e=.72;h=.95;base=[((x[0]-e,0),(x[-1]+e,0))]+[((a,0),(a,h)) for a in x];keep=[];lose=[]
    for a in [x[0]-e/2]+list((x[:-1]+x[1:])/2)+[x[-1]+e/2]: keep.append((base,((a,0),(a,h))))
    for i,a in enumerate(x): (keep if i in (0,m-1) else lose).append((base,((a,h*.5),(a+(.42 if i<m-1 else -.42)*(1 if i else -1)*(-1 if i==0 else 1)*1.,h*.92))))
    return keep,lose
if __name__=='__main__':
    W=143.;LAB=7.;R=0.;GAP=1.8;TOP=8.;BAND={6:58,7:34,8:27,9:21,10:17,11:15,12:14};H=TOP+sum(BAND.values())+GAP*(len(BAND)-1)+.6;fig=page(W+LAB,H);ax=canvas(fig);y=H-TOP;w=W;V=[]
    for k in K:
        h=BAND[k];n=2*k-5;b=w/n;g=min(.9,b*.09);keep,lose=places(k-1);assert len(keep)==k and len(lose)==k-5
        for j in range(n):
            row=j<k;ax.add_patch(plt.Rectangle((LAB+j*b+g/2,y-h),b-g,h,facecolor='#b0b0b0' if row else '#d4d4d4',edgecolor='none'))
            if k<=11:
                base,new=(keep+lose)[j];span=(k-4)+.72*2;s=min(h*.80/span,(b-g)*.62/.95);cx,cy=LAB+(j+.5)*b-.45*s,y-h/2;lw=max(.6,min(3.4,s*.42*72/25.4*.42))
                for p,q in base: ax.plot([cx+p[1]*s,cx+q[1]*s],[cy-p[0]*s,cy-q[0]*s],color='#6a6a6a',lw=lw,solid_capstyle='round',zorder=3)
                (p,q)=new;ax.plot([cx+p[1]*s,cx+q[1]*s],[cy-p[0]*s,cy-q[0]*s],color=INK,lw=lw*1.35,solid_capstyle='round',zorder=4)
        ax.text(LAB-2,y-h/2,str(k),fontsize=11,ha='right',va='center');new_w=w*k/n
        t=f'{k} of {n}';ax.text(LAB+w+2.2 if k>6 else LAB+W,y-h/2 if k>6 else H-1.,t,fontsize=12.5,ha='left' if k>6 else 'right',va='center' if k>6 else 'top');V+=[(LAB+new_w,y+(0 if k>6 else 1.)),(LAB+new_w,y-h)];w=new_w;y-=h+GAP
    V=np.array(V);ax.plot(V[:,0],V[:,1],color=INK,lw=1.1,zorder=8,solid_joinstyle='miter')
    print([round(V[2*i,0]-LAB,1) for i in range(7)],[round(W*ROW[k],1) for k in K]);save(fig,'steps',110)
