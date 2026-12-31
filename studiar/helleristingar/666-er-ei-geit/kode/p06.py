"""all 38 drawings between the dot and the goat, each a real figure, and the 81 steps between them"""
from approved import OK
from svg import *
import itertools
LT=pickle.load(open(S+'tal/lattice.pkl','rb'));lv=lambda s:len(s)//2-1
def parse(s):
    st=[];r=None
    for c in s:
        if c=='(': st.append([])
        else:
            z=st.pop()
            if st: st[-1].append(z)
            else: r=z
    return r
def smaller(s):
    A=graph(parse(s));o=set()
    for z in A:
        if len(A[z])==1: B={u:[w for w in A[u] if w!=z] for u in A if u!=z};o.add(free(B))
    if len(A)==2: o={'()'}
    return o
PICK={1:37632,2:97616,3:24565,5:62050,7:86738,9:1662,12:75902,16:85641,15:25253,18:78253,20:85322,24:53962,28:94655,27:3976,30:62047,36:73300,40:64385,42:88432,56:86463,45:33649,54:85637,60:31918,63:386,78:73661,84:86183,104:70763,152:60395,90:55869,117:77624,126:50758,156:74112,171:44588,228:91026,234:91149,276:27425,342:82564,444:93298,666:5090}
ROUTE=[1,2,3,5,12,24,36,84,156,444,666]
def order():
    """rows in every column so that few steps cross"""
    col={k:[name_of(s) for s in LT if lv(s)==k] for k in range(11)};up={name_of(b):[name_of(a) for a in smaller(b)] for b in LT if b!='()'};H=260.
    def ys(c): n=len(c);return {v:(j+.5)/n for j,v in enumerate(c)}
    def cost(col):
        Y={};[Y.update(ys(c)) for c in col.values()];o=0
        for k in range(1,11):
            E=[(Y[a],Y[b]) for b in col[k] for a in up[b]];o+=sum((p[0]-q[0])*(p[1]-q[1])<-1e-9 for p,q in itertools.combinations(E,2))+.35*sum(abs(a-b) for a,b in E)
        return o+sum(.6*abs(Y[v]-.5) for v in ROUTE)
    R=np.random.default_rng(3);best=None
    for t in range(12):
        c={k:list(R.permutation(v)) for k,v in col.items()};z=cost(c);go=True
        while go:
            go=False
            for k in c:
                for i,j in itertools.combinations(range(len(c[k])),2):
                    c[k][i],c[k][j]=c[k][j],c[k][i];q=cost(c)
                    if q<z-1e-9: z=q;go=True
                    else: c[k][i],c[k][j]=c[k][j],c[k][i]
        if best is None or z<best[0]: best=(z,{k:list(map(int,v)) for k,v in c.items()})
    return best,up
CX=[14.6,33.6,61,93.5,125.5,158,190,234,271,306,366];TOP,BOT=62,286
def spread():
    f=S+'heft/cache/order.pkl'
    if os.path.exists(f): (z,col),up=pickle.load(open(f,'rb'))
    else: r=order();pickle.dump(r,open(f,'wb'));(z,col),up=r
    P={};box={}
    for k,c in col.items():
        n=len(c);H=(BOT-TOP)/max(n,1);H=min(H,40);y0=(TOP+BOT)/2-H*n/2
        for j,v in enumerate(c): P[v]=(CX[k],y0+H*(j+.5));box[v]=((24.5 if k==3 else 26.5 if k==4 else 28.5) if k>1 else (5 if k==0 else 16),min(H-6.5,26))
    P[5]=(P[5][0]-3.5,P[5][1]+7);P[9]=(P[9][0]-3.5,P[9][1]+3);P[12]=(P[12][0]+2,P[12][1]-3);P[666]=(364,150);box[666]=(84,72);box[45]=(33,16);FG={v:Fig(PICK[v],x-box[v][0]/2,y-box[v][1]/2,*box[v]) for v,(x,y) in P.items()};HU={v:(F.g.convex_hull if v!=666 else F.g).buffer(2.1) for v,F in FG.items()}
    G=FG[666];hip=max((u for u in G.A if len(G.A[u])>2),key=lambda u:-G.pos[u][0]);P[666]=tuple(G.pos[hip]);o='';fg='';allh=unary_union(list(HU.values()));t=np.linspace(0,1,60)[:,None]
    for b,l in up.items():
        for a in l:
            red=a in ROUTE and b in ROUTE;(x0,y0),(x1,y1)=P[a],P[b];m=(x0+x1)/2;q=(1-t)**3*[x0,y0]+3*t*(1-t)**2*[m,y0]+3*t**2*(1-t)*[m,y1]+t**3*[x1,y1];L=LineString(q).difference(allh)
            L=[z for z in getattr(L,'geoms',[L]) if z.length>(.6 if red else 1.5)];L=[z for z in L if not(b==666 and z.coords[0][0]>P[666][0]-14)]
            if sum(z.length for z in L)<3: print('hardly seen',a,b,[round(z.length,1) for z in L])
            z_=''.join(f'<path d="{pl(np.asarray(z.coords))}" fill="none" stroke="{RD if red else "#b4b4b4"}" stroke-width="{1.5 if red else .5}"/>' for z in L)
            if red: fg+=z_
            else: o+=z_
    o+=fg
    for v,(x,y) in P.items():
        F=FG[v];o+=F.body();b=F.b;x=x if v==666 else (b[0]+b[2])/2
        if v!=666: o+=f'<text x="{x:.1f}" y="{b[3]+4.6:.1f}" font-family="Inter Display" font-weight="800" font-size="3.6" text-anchor="middle" fill="{RD if v in ROUTE else "#000"}">{v}</text>'
        ok=v in(1,666) or PICK[v] in OK[v]                # both readers count it so
        if not ok: print('wrong',v,PICK[v])
    o+=txt(364,150+72/2+22,'666',22,anchor='middle',track=-.02)
    L=o+txt(12,28,'There are 550 ways',21.5,track=-.04)+txt(12,47.5,'to draw this goat.',21.5,track=-.04)
    R=f'<g transform="translate(-210 0)">{o}</g>'
    t1='';t2='''<div class="t lead" style="left:14mm;top:11.5mm;width:176mm">Put down a dot and add one line at a time. Every path along the lines, from the dot to the goat, is one way to draw it, and it takes you through some of these 38 drawings. <b>Each of them has been left on a rock as a finished figure:</b> a swan, a cat, a spiral, a ship, a person with raised arms. The red path is the one on the page before. Here every drawing has the lowest of its numbers, so 6 is now 5 and 37 is 24.</div>'''
    return (L,t1),(R,t2)
if __name__=='__main__':
    (a,t1),(b,t2)=spread();html([(6,a,t1),(7,b,t2)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1','6','7'])
    from PIL import Image
    A,B=[Image.open(S+f'heft/pages/t0{k}.png') for k in (6,7)];I=Image.new('RGB',(A.width+B.width,A.height));I.paste(A,(0,0));I.paste(B,(A.width,0));I.save(S+'heft/pages/spread6.png');print(I.size)
