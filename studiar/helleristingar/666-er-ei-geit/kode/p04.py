"""a goat comes apart in only one way: 666 = 2 x 3 x 3 x 37"""
from svg import *
def page():
    F=Fig(5090,26,59,162,152,N=2400,sig=1.6);u=max(heldat(F.r,666),key=lambda a:len(F.A[a]));Q=parts(F,u);o='';info=[(int(PR[number(held(F.A,v,u))-1]),g.bounds,g) for v,g in Q]
    horns=sorted([q for q in info if q[0]==3],key=lambda q:q[1][1])
    mv={}
    for n,b,g in info:
        if n==37: d=(-12,14)
        elif n==2: d=(10,13)
        elif g is horns[0][2]: d=(8,-6)
        else: d=(-8,3)
        h=af.translate(g,*d);b=h.bounds;o+=f'<path d="{d_of(h)}" fill="{"#000" if n==37 else RD}" fill-rule="evenodd"/>'
        if n==37:
            o+=txt(b[0]+85,b[1]+38,'37',24,track=-.05);hip=max((z for z in F.A if len(F.A[z])>2 and z!=u),key=lambda z:len(F.A[z]));p=F.pos[hip]+np.array(d);print('hip',number(held(F.A,hip,u)) if u in F.A[hip] else None)
            o+=f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="2.1" fill="#fff" stroke="{RD}" stroke-width="1.1"/>'+txt(p[0]+1,p[1]-6.4,'12',10.5,'Inter Display',900,'middle',track=-.04)
            for z in F.A[hip]:
                if z==u: continue
                w=[hip,z]
                while len(F.A[w[-1]])==2: w.append([x for x in F.A[w[-1]] if x!=w[-2]][0])
                e=F.pos[w[-1]]+np.array(d);m=int(PR[number(held(F.A,z,hip))-1]);q=(-8.5,-7) if m==3 else ((-7.5,-1) if abs(e[0]-p[0])<12 else (4,3.5));print(m,np.round(e,1));o+=txt(e[0]+q[0],e[1]+q[1],str(m),10.5,'Inter Display',900,'middle' if m!=3 else 'start',track=-.04)
        elif n==2: o+=txt(b[2]-1,b[3]-8,'2',24,color=RD,track=-.05)
        elif g is horns[0][2]: o+=txt(b[0]-3,b[1]+33,'3',24,'Inter Display',900,'end',RD,track=-.05)
        else: o+=txt(b[0]+22,b[3]-14,'3',24,color=RD,track=-.05)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:46pt">A goat comes apart in only one way.</h1>'
    t+='<div class="t" style="left:12.8mm;top:233mm;width:190mm;font:900 41pt/1 \'Inter Display\';letter-spacing:-.035em">666 = <span class="r">2 × 3 × 3</span> × 37</div>'
    t+='<div class="t" style="left:14mm;top:254mm;width:87mm;font-size:9.8pt;line-height:1.42"><p>Take it apart at the neck, and four drawings lie there. A head: one straight line, <b>2</b>. Two horns: lines that bend once, <b>3</b> and <b>3</b>. And everything that hangs on the back. Two legs and a tail meet at the hip: 2&nbsp;×&nbsp;2&nbsp;×&nbsp;3&nbsp;=&nbsp;<b>12</b>. The back is one more line, and the 12th prime is <b>37</b>.</p></div>'
    t+='<div class="t" style="left:109mm;top:254mm;width:87mm;font-size:9.8pt;line-height:1.42"><p>The four numbers are primes, and a prime is a drawing you hold by the tip of a single line. There is nothing to take apart. Each number is a product of primes in one way only. So a goat that you hold by the neck comes apart in one way only.</p></div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(4,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','4'])
