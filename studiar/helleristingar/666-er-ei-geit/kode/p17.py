"""one drawing, five things: 182"""
from svg import *
def bent(F):
    """the one line with a bend, as node pairs"""
    A=F.A;o=[]
    for u in A:
        if len(A[u])<3: continue
        for v in A[u]:
            w=[u,v]
            while len(A[w[-1]])==2: w.append([x for x in A[w[-1]] if x!=w[-2]][0])
            if len(w)>2: o.append(w)
    return o
def red(F):
    B=bent(F);assert len(B)==1 or len(B)==2,(F.r['i'],B);e={frozenset(x) for w in B[:1] for x in zip(w,w[1:])};R=[tuple(x) for x in e]
    return F.body()+f'<path d="{d_of(region(F,[R,[(a,b) for a,b,_ in F.E if frozenset((a,b)) not in e]],grow=.04)[0])}" fill="{RD}" fill-rule="evenodd"/>'
def page():
    o='';put=[(Fig(46751,14,43,182,60,.5,1,N=2400,sig=1.6),'A ship','Häggvall, Lyse, Sweden'),(Fig(66569,14,122,80,68,0,1,N=2400,sig=1.5),'A horse','Sør-Trøndelag, Norway'),(Fig(87285,116,122,80,68,1,1,N=2400,sig=1.5),'An ibex','Ukhtasar, Armenia'),(Fig(70795,24,207,60,66,0,1,N=2400),'A person','painted at Brandberg, Namibia')]
    for F,s,w in put:
        if name(F.A)[0]!=182: print('not 182',F.r['i'],name(F.A)[0])
        b=F.b;o+=red(F)+txt(b[0],b[3]+6.4,s,4.2,'Inter Display',800,track=-.015)+txt(b[0],b[3]+10.6,w,2.9,'Inter',500)
    o+=txt(97.4,238.5,'182',41,track=-.045)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">This ship is a horse.</h1>'
    t+='<div class="t" style="left:100mm;top:245mm;width:96mm;font-size:11.4pt;line-height:1.38"><p>All four are the same drawing. Each has one line that bends, here in red: a prow, a tail, a horn, a head.</p><p>We counted 182 on 983 figures in 21 countries. One more is waiting on the next page.</p></div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(17,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','17'])
