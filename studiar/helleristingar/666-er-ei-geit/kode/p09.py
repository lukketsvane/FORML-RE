"""the lowest common multiple of a chair and a goat is a dancer, their greatest common divisor a swan"""
from svg import *
edit(4329,split=[(6,1000001,1000003)],unbend=[1000001])
def painted(F,n,red,ring=True,pick=None):
    """figure in black, with one line for each of the red factors in red"""
    u=max(heldat(F.r,n),key=lambda a:len(F.A[a]));Q=sorted([(int(PR[number(held(F.A,v,u))-1]),v,E) for v,E in ring_of(F,u)],key=lambda q:(q[0],-seglen(F,q[2][0])));red=list(red);R=[];B=[]
    if pick: Q=[Q[z] for z in pick]
    for f,v,E in Q:
        if f in red: red.remove(f);R+=E
        else: B+=E
    assert not red
    if B: o=F.body()+f'<path d="{d_of(region(F,[R,B],grow=.05)[0])}" fill="{RD}" fill-rule="evenodd"/>'
    else: o=F.body(RD)
    return o+(F.ring(u=u,r=1.5,w=.8,color='#000') if ring else ''),[q[0] for q in Q]
def eq(x,y,n,black,size=6.2,anchor='start'):
    """n = the factors, the shared 2 x 3 in red"""
    r=f'<tspan fill="{RD}">2 × 3</tspan>';L=[str(k) for k in black if k<=2]+[r]+[str(k) for k in black if k>2]
    return txt(x,y,f'<tspan font-weight="900">{n}</tspan> = '+' × '.join(L),size,'Inter Display',700,anchor,track=-.02)
def page():
    o='';put=[(Fig(46146,14,75,60,62,0,1),12,None),(Fig(77590,96,69,100,68,1,1),78,None),(Fig(4329,70,150,128,124,1,1),156,None),(Fig(62050,14,219,50,41,0,1),6,None)]
    for F,n,pick in put: s,q=painted(F,n,[2,3],pick=pick);o+=s;print(n,q,[round(float(x),1) for x in F.b])
    o+=eq(14,146.5,12,[2])+eq(196,146.5,78,[13],anchor='end')+eq(196,284,156,[2,13],anchor='end')+eq(14,269,6,[])
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:46pt">What is the lowest common multiple of a chair and a goat?</h1>'
    t+='<h1 class="t" style="left:12.6mm;top:160mm;width:90mm;font-size:46pt">A dancer.</h1>'
    t+='<h2 class="t" style="left:13.2mm;top:181.5mm;width:70mm;font-size:17pt;line-height:1.08">And their greatest<br>common divisor?</h2><h1 class="t r" style="left:12.6mm;top:196mm;width:90mm;font-size:46pt">A swan.</h1>'
    t+='<div class="t s" style="left:14mm;top:273mm;width:86mm">The part in red is the same drawing all four times: 6, the largest number that goes into both 12 and 78. The smallest that both go into is 156. The chair is really an animal, painted at Rocotuyoc, Peru. The goat is an ibex at Kyzyl-Kel, Russia, the dancer is at Campanine, Italy, and the swan at Lake Onega, Russia.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(9,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1','9'])
