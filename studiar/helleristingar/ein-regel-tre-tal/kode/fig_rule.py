"""One rule. a: from a figure to its form. b: a figure with five limbs has seven stretches; a sixth limb can go on any of them. c: what the seven places give, and what is found."""
import sys,json;sys.path.insert(0,'work')
from base import *;from axis import *
P=[0,.27,.5,.73,1.];L=.34
SEG=[((P[0],0),(P[1],0)),((P[1],0),(P[2],0)),((P[2],0),(P[3],0)),((P[3],0),(P[4],0)),((P[1],0),(P[1]-.03,-L)),((P[3],0),(P[3]+.03,-L)),((P[2],0),(P[2],L))]
def spine5(ax,x,y,w,new=None,color=MID,lw=1.1):
    pt=lambda u,v:(x+(u-.5)*w,y+v*w)
    for a,b in SEG: p,q=pt(*a),pt(*b);ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=lw,solid_capstyle='round',zorder=2)
    if new is not None:
        a,b=np.array(SEG[new][0]),np.array(SEG[new][1]);m=a+(b-a)*(.5 if new<4 else .56);d=np.array({0:(0,.25),1:(0,-.25),2:(0,-.25),3:(0,.25),4:(-.21,-.02),5:(.21,-.02),6:(.21,.05)}[new]);p,q=pt(*m),pt(*(m+d));ax.plot([p[0],q[0]],[p[1],q[1]],color=INK,lw=2.1,solid_capstyle='round',zorder=3)
    return pt
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i');W,H=141,128;fig=page(W,H);ax=canvas(fig);i=59228;fid=D.id[i];s=33;y=H-19;one=forms(6,True)[0]
    assert D.k_t33[i]==6 and D.cub_t33[i]==one==D['c1.5'][i]
    X=[18,54,90,125];figure(ax,fid,X[0],y,s);figure(ax,fid,X[1],y,s,color='#c4c4c4');axis(ax,fid,X[1],y,s,color=INK,lw=1.1);axis(ax,fid,X[2],y,s,color=INK,lw=1.1,dots=3.4);icon(ax,one,X[3],y,25,1.1,kind=spine)
    for a,b in zip(X[:-1],X[1:]): ax.annotate('',xy=((a+b)/2+3.2,y),xytext=((a+b)/2-3.2,y),arrowprops=dict(arrowstyle='-|>',lw=.6,color=INK,mutation_scale=7))
    ax.text(0,H-.5,'a',fontsize=11,weight='semibold',va='top');ax.text(0,H-42,'b',fontsize=11,weight='semibold',va='top')
    y=H-54;pt=spine5(ax,W/2,y,33,color=INK,lw=1.4)
    for n,(a,b) in enumerate(SEG):
        a,b=np.array(a),np.array(b);p=pt(*((a+b)/2 if n<4 else b));off=(0,2.4) if n<4 else (0,-2.7) if n<6 else (0,2.7);ax.text(p[0]+off[0],p[1]+off[1],str(n+1),fontsize=9.5,ha='center',va='center')
    y=H-81;w=17.4;xs=[9.6+j*18.9+(6 if j==6 else 0) for j in range(7)]
    for n in range(7): spine5(ax,xs[n],y,w,new=n);ax.text(xs[n],y-10.4,str(n+1),fontsize=9.5,ha='center',va='center')
    ax.plot([xs[0]-8,xs[5]+8],[y-13.6]*2,color=INK,lw=.5);ax.plot([xs[6]-8,xs[6]+8],[y-13.6]*2,color=INK,lw=.5)
    E=D[usable(D)&~D.dup];h=E[(E.k_t33==6)&(E.mclass=='anthropomorph')];c=h[h['c1.0']==h.cub_t33];sh=lambda q:100*(q.cub_t33==one).mean();mid=(xs[0]+xs[5])/2;Z=json.load(open('work/sixth.json'));num=lambda n:f'{n:,}'.replace(',','\u2009')
    ax.text(mid+36,y-17,'on one line',ha='center',va='center',fontsize=10);ax.text(xs[6],y-17,'three pairs',ha='center',va='center',fontsize=10)
    al,cl=Z['all'],Z['cut 1.0']
    R=[('Counted: six places, and one',600/7),(f'Found on rock: {num(len(h))} human figures',sh(h)),(f'     the {num(len(c))} with every joint clear',sh(c)),(f'Watched: {num(al["n"])} sketches as they got a sixth limb',100-100*al['share']),(f'     the {num(cl["n"])} with every joint clear',100-100*cl['share'])]
    for r,(t,a) in enumerate(R):
        yy=y-22.6-r*4.9;ax.text(xs[0]-8,yy,t,fontsize=10,va='center');ax.text(mid+39.5,yy,f'{a:.1f}',fontsize=10,va='center',ha='right');ax.text(xs[6]+3,yy,f'{100-a:.1f}',fontsize=10,va='center',ha='right')
    print(R);fig.savefig('work/figs/rule.pdf');fig.savefig('work/figs/rule.png',dpi=150)
