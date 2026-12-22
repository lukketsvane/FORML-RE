"""A scale for design: how many tosses of a coin the reasons behind a kind of thing decide for each thing made. Nothing is the count."""
import sys,json;sys.path.insert(0,'palladio');sys.path.insert(0,'work')
import pandas as pd
from fig_villas import *
if __name__=='__main__':
    T=json.load(open('work/tosses.json'));D=pd.read_parquet('work/D.parquet',columns=['id','i']).set_index('i');W_,H=141,74;fig=page(W_,H);ax=canvas(fig);x0=58;u=48.;rh=8.6;top=H-5;X=lambda t:x0+u*t
    R=[('Painted figures',T['painted'],74372),('People',T['people'],25664),('Other four-legged animals',T['four-legged'],40736),('Goats, sheep, ibexes',T['goats'],39717),('Chairs with six limbs',T['chairs with six'],'chair'),('Ships',T['ships'],63783),('Palladio’s villas',dict(tosses=T['villas']['rule2']),'villa')]
    y1=top-rh*(len(R)-.35);ax.plot([X(0)]*2,[y1,top+2.2],color=INK,lw=.7,zorder=1)
    for t in (.5,1,1.5): ax.plot([X(t)]*2,[y1,top+2.2],color=HAIR,lw=.4,zorder=0)
    for t,s in ((0,'0'),(.5,'.5'),(1,'1'),(1.5,'1.5')): ax.text(X(t),y1-1.4,s,ha='center',va='top',fontsize=9.5)
    ax.text(X(0),y1-6,'the count',ha='center',va='top',fontsize=9.5);ax.text(X(.93),y1-6,'tosses of a coin decided for each',ha='center',va='top',fontsize=9.5)
    for n,(name,r,i) in enumerate(R):
        y=top-rh*(n+.35);ax.text(9.6,y,name,ha='left',va='center',fontsize=9.6)
        if isinstance(i,int): figure(ax,D.id[i],3.8,y,7.2)
        elif i=='villa': z=next(z for s in L for z in L[s] if 'Malcontenta' in [v for v in V if of(v)==z[0]]);plan(ax,z[0],0,y-2.35,7.2,4.8,INK,.5)
        else:
            for a,b,c,d,w in ((1.6,-3.3,1.6,3.4,1.0),(1.6,-.2,5.8,-.2,1.3),(5.6,-.2,5.6,-3.3,1.0)): ax.plot([a,c],[y+b,y+d],color=INK,lw=w*1.6,solid_capstyle='round')
        if 'lo' in r: ax.plot([X(max(r['lo'],-.02)),X(r['hi'])],[y,y],color=INK,lw=.8,zorder=3)
        ax.plot(X(r['tosses']),y,'o',ms=5.6,mfc='white' if i=='villa' else INK,mec=INK if i=='villa' else 'white',mew=1. if i=='villa' else .6,zorder=5)
        ax.text(X(max(r.get('hi',0),r['tosses']))+2.4,y,'0' if abs(r['tosses'])<.005 else f"{r['tosses']:.2f}".lstrip('0') if r['tosses']<.3 or i==63783 else f"{r['tosses']:.1f}".lstrip('0'),ha='left',va='center',fontsize=9.6)
    fig.savefig('work/figs/scale.pdf');fig.savefig('work/figs/scale.png',dpi=170)
