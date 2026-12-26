"""A card for the field: thirty figures with six to ten limbs, how many rows the count expects, how many there are, and what the difference says. The rings stand round the forks: two on a row, three on the other.
usage: field_draw.py [out.pdf] [alt]     alt: a limb is measured by its own breadth, as the program does it, and the points are hundredths, so that they do not lean"""
import sys;sys.path[:0]=['v12/skill','work'];ARG=sys.argv[1:];sys.argv=sys.argv[:1]
import warnings;warnings.filterwarnings('ignore')
from openw import *
from draw import *
import cut as CUT
from fig_globe import beast
from matplotlib.patches import Rectangle,Circle
from matplotlib.textpath import text_to_path
from matplotlib.font_manager import FontProperties
ALT='alt' in ARG;OUT=ARG[0] if ARG else 'v12/skill/look/field_new.pdf'
E,M,C,S,Z=sets();c=E.mclass;ID=pd.read_parquet('work/D.parquet').set_index('i').id;UP=14.;W,H=141,184+UP;fig=page(W,H);ax=canvas(fig)
ax.plot([.4,W-.4,W-.4,.4,.4],[.4,.4,H-.4,H-.4,.4],color=INK,lw=.7)
ROW={k:next(f for f,p in zip(CODE[k],PAIR[k]) if p==2) for k in range(6,11)};PR={k:next(l for l,p in zip(LAW[k],PAIR[k]) if p==2) for k in range(6,11)};print('rows by the count',{k:round(float(p),3) for k,p in PR.items()})
row,other=ROW[8],[f for f,p in zip(CODE[8],PAIR[8]) if p==3][0];kw=dict(spread=1.15,w=(.05,.06),bend=.35,rough=1.35)
# ---- the two drawings and their forks
def forks(code,s):
    """where the forks of the drawing are, in shares of its size: a joint that two limbs come from"""
    r=np.random.default_rng(CUT.seed(code,s));seg,br=CUT.lay(code,r,**{a:v for a,v in kw.items() if a!='rough'});_,tr,_,_=CUT.trace(seg,br,r,rough=kw['rough']);A={};X={}
    for u,v,q in seg: A.setdefault(u,[]).append(v);A.setdefault(v,[]).append(u);X[u]=q[0];X[v]=q[-1]
    return [tr(X[u][None])[0] for u in A if len(A[u])==3 and sum(len(A[v])==1 for v in A[u])==2]
def ring(q,r=2.5): ax.add_patch(Circle(q,r,facecolor='none',edgecolor='white',lw=2.5,zorder=5));ax.add_patch(Circle(q,r,facecolor='none',edgecolor=INK,lw=.85,zorder=6))
for x,YD,code,s,z,co,n in ((36.5,160.6+UP,row,2,50,'#9c9c9c',2),(104.5,161.4+UP,other,3,40.5,INK,3)):
    CUT.cut(ax,code,x,YD,z,s=s,color=co,**kw);F=forks(code,s);assert len(F)==n;[ring(q*z+np.array([x,YD])) for q in F]
for x,a,b in ((36.5,'two forks:','a row'),(104.5,'three forks:','not a row')): ax.text(x,136.4+UP,f'{a} {b}',fontsize=13,ha='center',style='italic')
# ---- the steps, set line by line; *so* is italic
FP={k:FontProperties(family='Crimson Pro',style=v) for k,v in (('n','normal'),('i','italic'))}
def wide(t,st,fs): p=FP[st].copy();p.set_size(fs);return text_to_path.get_text_width_height_descent(t,p,False)[0]*25.4/72
def flow(x,y,w,text,fs,lead):
    """ragged lines no longer than w; returns how many"""
    T=[];st='n'
    for word in text.split(' '):
        a=word
        if a.startswith('*'): st='i';a=a[1:]
        end=a.rstrip('.,:;').endswith('*') or a.endswith('*');a=a.replace('*','');T.append((a,st))
        if end: st='n'
    L=[[]];sp=wide('a b','n',fs)-wide('ab','n',fs);X=0
    for a,s in T:
        d=wide(a,s,fs)
        if L[-1] and X+sp+d>w: L.append([]);X=0
        X+=(sp if L[-1] else 0)+d;L[-1].append((a,s))
    for i,l in enumerate(L):
        X=x;j=0
        while j<len(l):                                                  # words of one kind of type go down as one piece
            k=j
            while k<len(l) and l[k][1]==l[j][1]: k+=1
            t=' '.join(a for a,_ in l[j:k]);ax.text(X,y-i*lead,t,fontsize=fs,ha='left',va='baseline',style='italic' if l[j][1]=='i' else 'normal');X+=wide(t,l[j][1],fs)+sp;j=k
        print(f'   {X-sp-x:5.1f}',' '.join(a for a,_ in l))
    return len(L)
LIMB='Whatever sticks out by more than it is broad at the root is a limb.' if ALT else 'Whatever sticks out by more than the figure is broad there is a limb.'
PTS='Give each figure points: 86 for six limbs, 67 for seven, 48 for eight, 34 for nine, 22 for ten. Add them up and divide by a hundred. That is how many rows the count expects.' if ALT else 'Give each figure points: nine for six limbs, seven for seven, five for eight, three for nine, two for ten. Add them up and divide by ten. That is how many rows the count expects.'
STEPS=['Find thirty figures of one kind, on one coast or in one book, with six to ten limbs each. Ships are the easiest. Never chalk a carving or step on it.',f'Fill the figure in your mind. {LIMB} So are the two ends of a hull, but a round head only if it has a neck.',
'Pass over those where more than three lines meet in one point, or nearly do. Of people that is three in four, so be patient.',PTS,
'Count the forks in each. A *fork* is two limbs that come from one joint. Two forks: *a row*. Three or more: *not a row*. Then count the rows.',
'Find below how many rows more or fewer you have than the count expects. In the grey, luck is enough. Outside it something probably steered, but luck goes there about one time in twenty, and oftener if one hand made many of the thirty.']
y=126.+UP;FS=10.2;LEAD=4.6;GAP=2.5
for n,s in enumerate(STEPS): ax.text(5,y,str(n+1),fontsize=11,weight='semibold',va='baseline');y-=flow(10.5,y,125.6,s,FS,LEAD)*LEAD+GAP
print('last line of the text at',round(y+GAP+LEAD,1))
# ---- the kinds and the scale
K=[('Real\nmammals',M[M.set.str.contains('mammal')],'9c6b6dd4'),('People',E[c=='anthropomorph'],135),('The count',None,None),('Painted\nfigures',E[E.technique=='painting'],74449),('Other\nfour-legged',E[c=='quadruped_other'],1946),('Goats',E[c=='caprid'],90693),('Ships',E[c=='bronze_age_ship'],4830)]
x0,x1,top,lo,hi=9,132,17,-12,12;X=lambda v:x0+(x1-x0)*(v-lo)/(hi-lo);cy=51.4
q=E[E.k_t33.between(6,10)&(E['c1.0']==E.cub_t33)];b=1.96*np.sqrt(30*np.mean([PR[k]*(1-PR[k]) for k in q.k_t33]));print('luck +-',round(b,2))
ax.add_patch(Rectangle((X(-b),top-1.5),X(b)-X(-b),3,facecolor='#d9d9d9',edgecolor='none',zorder=1));ax.plot([x0,x1],[top,top],color=INK,lw=.8,zorder=3)
for v in range(lo,hi+1): ax.plot([X(v)]*2,[top-(1.5 if v%4 else 2.6),top],color=INK,lw=.6,zorder=3)
for v in range(lo,hi+1,4): ax.text(X(v),top-3.4,f'+{v}' if v>0 else f'−{-v}' if v else '0',fontsize=10,ha='center',va='top')
for j,(n,q,i) in enumerate(K):
    x=11.5+19.67*j;s=14;z=q is None
    if z: v=0;CUT.cut(ax,other,x,cy,s,s=5,**kw)
    else:
        q=q[q.k_t33.between(6,10)&(q['c1.0']==q.cub_t33)];v=30*np.mean([(f==ROW[k])-PR[k] for f,k in zip(q.cub_t33,q.k_t33)])
        if isinstance(i,str): beast(ax,next(k for k in q.key if k.startswith(i)),x,cy,s,INK)
        else: figure(ax,ID[i],x,cy,s)
    for i_,l_ in enumerate(n.split('\n')): ax.text(x,cy-11.9-3.9*i_,l_,fontsize=9.6,ha='center',va='baseline',weight='semibold' if z else 'normal')
    ax.plot([x,X(v)],[cy-18.2,top+2.2],color=INK if z else '#a8a8a8',lw=1.2 if z else .6,zorder=2);ax.plot(X(v),top,'o',ms=5 if z else 4,color=INK,mec='white',mew=.6,zorder=5);print(n.replace('\n',' '),round(v,1),'' if z else len(q))
ax.text(W/2,5.2,'rows more or fewer than the count expects, in thirty figures',fontsize=9.6,ha='center',va='center',style='italic')
fig.savefig(OUT);fig.savefig('v12/skill/look/'+OUT.split('/')[-1].replace('.pdf','.png'),dpi=130);print(OUT)
