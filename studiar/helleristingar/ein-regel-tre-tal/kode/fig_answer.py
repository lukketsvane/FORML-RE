"""How much was chosen. A hundred clear figures from rock beside a hundred thrown by the count, with as many limbs, two and two with the same form. At the foot those that find no partner. Below, how many are left over of a hundred of each kind (answer.json)."""
import sys,json;sys.path.insert(0,'work')
from base import *;from throw import throw,code;from draw import *;from trees import parse
AVOID={59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956}      # hooked crosses, letters, and "goats" that are deer
def pairs(c): A=parse(c);return sum(sum(len(A[v])==1 for v in A[u])==2 for u in A if len(A[u])==3)
ROW={k:[f for f in forms(k,True) if pairs(f)==2][0] for k in range(6,13)}
def lots(E):
    """how many of a hundred: the overlap of the shares found and counted, and what is left on either side, by largest remainder"""
    N=len(E);R={};C={}
    for k in range(6,13):
        q=E[E.k_t33==k]
        for i,f in enumerate(forms(k,True)): R[k,f]=(q.cub_t33==f).sum()/N;C[k,f]=len(q)/N*LAW[k][i]
    def deal(p,n):
        a={x:int(v*100) for x,v in p.items()};r=sorted(p,key=lambda x:-(p[x]*100-a[x]))
        for x in r[:n-sum(a.values())]: a[x]+=1
        return {x:v for x,v in a.items() if v}
    m={x:min(R[x],C[x]) for x in R};n=round(100*sum(m.values()));return deal(m,n),deal({x:R[x]-m[x] for x in R},100-n),deal({x:C[x]-m[x] for x in R},100-n)
if __name__=='__main__':
    D=pd.read_parquet('work/D.parquet').set_index('i',drop=False);U=D[usable(D)&~D.dup];E=U[U.k_t33.between(6,12)&(U['c1.0']==U.cub_t33)];both,rock,cast=lots(E);r=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 5)
    show=lambda d:{f"{k}{'r' if f==ROW[k] else 'b'}":sum(v for (a,g),v in d.items() if a==k and (g==ROW[k])==(f==ROW[k])) for (k,f) in d};print('pairs',sum(both.values()),show(both),'| left on the rock',show(rock),'| left of the thrown',show(cast))
    # the figures from rock by lot, in the shares found
    whole=(E.share>=.97)&(E.ink/E.area>=.95)&(E.holes<=1)&(E.rough<1.12);pool={x:list(r.permutation([i for i in E[whole&(E.k_t33==x[0])&(E.cub_t33==x[1])].i if i not in AVOID])) for x in sorted(set(both)|set(rock))};print('whole outlines to draw from',int(whole.sum()),'fewest for a form',min(len(v) for v in pool.values()))
    # the thrown: grown by the rule until each form that is wanted has come as often as it is wanted
    want={};G={}
    for d in (both,cast):
        for x,v in d.items(): want[x]=want.get(x,0)+v
    for k in sorted({k for k,_ in want}):
        sd=0
        while any(len(G.get((k,f),[]))<v for (a,f),v in want.items() if a==k):
            sd+=1;g=throw(k,70000+1000*k+sd,B=.052)
            if g is None: continue
            f=code(g)
            if len(G.get((k,f),[]))<want.get((k,f),0): G.setdefault((k,f),[]).append(g)
            assert sd<4000,(k,)
    order=sorted(both,key=lambda x:(x[1]!=ROW[x[0]],x[0],x[1]));P=[(x,pool[x].pop(),G[x].pop()) for x in order for _ in range(both[x])];A=[(x,pool[x].pop()) for x in sorted(rock) for _ in range(rock[x])];B=[(x,G[x].pop()) for x in sorted(cast) for _ in range(cast[x])]
    print('from rock',[int(p[1]) for p in P],[int(a[1]) for a in A])
    from matplotlib.patches import FancyBboxPatch
    W,H=141,177.6;fig=page(W,H);ax=canvas(fig);NC=8;CW,RH=W/NC,10.35;y0=H-4.6;s=7.5;col=lambda x:'#8f8f8f' if x[1]==ROW[x[0]] else INK;TILE='#f1f1f1'
    tile=lambda cx,cy,w,h:ax.add_patch(FancyBboxPatch((cx-w/2+.8,cy-h/2+.8),w-1.6,h-1.6,boxstyle='round,pad=.8,rounding_size=1.1',facecolor=TILE,edgecolor='none',zorder=1))
    for t,x in (('rock',-4),('thrown',4)): ax.text(CW/2+x,H,t,fontsize=8.8,style='italic',ha='center',va='top')
    for n,(x,i,g) in enumerate(P):
        cx,cy=(n%NC+.5)*CW,y0-(n//NC+.5)*RH;tile(cx,cy,CW-1.1,RH-1.1);soft(ax,E.at[i,'id'],cx-4,cy,s,color=col(x));g.show(ax,cx+4,cy,s,n,color=col(x),N=300,rough=1.2,thick=1.05)
    y=y0-(-(-len(P)//NC))*RH-3.6;n=len(A)
    for t,L in (('Left over on the rock',A),('Left over among the thrown',B)):
        ax.text(0,y,t,fontsize=8.8,style='italic',va='center')
        for j,q in enumerate(L):
            cx,cy=(j+.5)*W/n,y-7.1;tile(cx,cy,W/n-1.1,RH-1.1)
            if L is A: soft(ax,E.at[q[1],'id'],cx,cy,s,color=col(q[0]))
            else: q[1].show(ax,cx,cy,s,500+j,color=col(q[0]),N=300,rough=1.2,thick=1.05)
        y-=15.2
    O=json.load(open('work/answer.json'));y+=.2;h=np.random.default_rng(8);x0,dx=34,(W-34-7)/100
    ax.text(0,y,'Left over of a hundred',fontsize=8.8,style='italic',va='center')
    for t,k in (('ships','ships'),('goats','goats'),('other four-legged','four-legged'),('people','people'),('paintings','painted')):
        y-=4.5;m=round(O[k]['change']);ax.text(0,y,t,fontsize=8.8,va='center');ax.text(W,y,str(m),fontsize=9.2,ha='right',va='center')
        for j in range(100):
            on=j<m;l=1.7 if on else 1.15;a=h.normal(0,.13);ax.plot([x0+(j+.5)*dx-a,x0+(j+.5)*dx+a],[y-l*h.uniform(.9,1.1),y+l*h.uniform(.9,1.1)],color=INK if on else '#bdbdbd',lw=1.15 if on else .8,solid_capstyle='round')
    print('foot',round(y,1));fig.savefig('work/figs/answer.pdf');fig.savefig('work/figs/answer.png',dpi=150)
