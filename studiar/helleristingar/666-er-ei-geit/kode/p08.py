"""666 is also a person: the goat stands up"""
from svg import *
def frames(goat=5090,man=50987,n=8):
    """in-between shapes, drawn: every line swings from the goat's place to the person's. (black part, red part), y down, about one unit high"""
    f=S+f'heft/cache/stand_{goat}_{man}_{n}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    from stand import match,pose,flesh
    L,G,H=match(goat,man);n0=G['back'][0][0][0];n1=H['back'][0][0][0];o=[]
    for t in np.linspace(0,1,n):
        q=pose(L,t,n0,n1);o.append(tuple(af.scale(flesh(q,k),1,-1,origin=(0,0)) for k in (('back','l0','l1','tail'),('head','a0','a1'))))
    pickle.dump(o,open(f,'wb'));return o
def two(F,extra=.12):
    """black, with head and horns (or arms) in red"""
    u=max(heldat(F.r,666),key=lambda a:len(F.A[a]));Q=parts(F,u);R=unary_union([g.buffer(extra) for v,g in Q if int(PR[number(held(F.A,v,u))-1])!=37]).intersection(F.g);return F.body()+f'<path d="{d_of(R)}" fill="{RD}" fill-rule="evenodd"/>'
def page():
    o='';A=Fig(5090,14,48,96,92,0,1,N=2400,sig=1.6);B=Fig(50987,122,44,74,96,1,1,N=2400,sig=1.9);o+=two(A)+two(B)
    X=frames();n=len(X);w=182/n;y=152
    for k,(b,r) in enumerate(X):
        G=b.union(r).bounds;s=min((w-3)/(G[2]-G[0]),26/(G[3]-G[1]));T=lambda g:af.translate(af.scale(g,s,s,origin=(0,0)),14+w*k+(w-s*(G[2]-G[0]))/2-s*G[0],y+27-s*G[3])
        o+=f'<path d="{d_of(T(b))}" fill="#000"/><path d="{d_of(T(r))}" fill="{RD}"/>'
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">666 is also a person.</h1>'
    t+='<div class="t" style="left:14mm;top:195mm;width:184mm;font:800 20.5pt/1.18 \'Inter Display\';letter-spacing:-.025em">“Let him that hath understanding count the number of the beast: for it is the number of a man; and his number is Six hundred threescore and six.”</div><div class="t" style="left:14.2mm;top:223.5mm;font-size:9pt">Revelation 13:18, King James Version</div>'
    t+='<div class="t" style="left:14mm;top:243mm;width:87mm;font-size:9.6pt;line-height:1.42">The horns are arms. The head stays the head, the back stays the back, and what is left is two legs and one more line. The goat was carved in the Geghama Mountains in Armenia, the person at Drang Das on the upper Indus in Pakistan. The six steps between them are ours.</div>'
    t+='<div class="t" style="left:109mm;top:243mm;width:87mm;font-size:9.6pt;line-height:1.42">It is luck that the number happens to be 666. It is no luck that a goat and a person can be the same drawing, line for line. The program that counted for us finds 666 on 30 figures in ten countries. Most of them are people.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(8,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','8'])
