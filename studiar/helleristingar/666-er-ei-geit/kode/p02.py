"""two moves make every drawing: legs, a body, a head and arms, all cut out of one figure; the first primes; the abstract"""
from svg import *
WHO=44611
def page():
    H=76;F0=Fig(WHO,0,0,200,H,0,0,N=2400,sig=1.6);A=F0.A;J=sorted([u for u in A if len(A[u])>2],key=lambda u:F0.pos[u][1]);sho,hip=J;assert len(J)==2
    def cut(F):
        h=parts(F,hip);s=parts(F,sho);legs=[g for v,g in h if len(A[v])==1];Y=max((g for v,g in s if v==hip or len(A[v])>1),key=lambda g:g.area);L=unary_union([g.buffer(.02) for g in legs]).intersection(F.g);return legs,L,Y,unary_union([g for g in (q for v,q in s) if g is not Y])
    legs,L,Y,top=cut(F0);w=[L.bounds[2]-L.bounds[0],Y.bounds[2]-Y.bounds[0],F0.b[2]-F0.b[0]];print('widths',np.round(w,1),number(held(A,sho)))
    base=143.;o='';gap=(182-(w[0]+9)-w[0]-w[1]-w[2])/3;x=14
    put=lambda g,dx,dy,c:f'<path d="{d_of(af.translate(g,dx,dy))}" fill="{c}" fill-rule="evenodd"/>'
    ring=lambda p:f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="1.7" fill="#fff" stroke="{RD}" stroke-width=".9"/>'
    dy=base-F0.b[3];mid=[]
    # two legs, apart
    lg=sorted(legs,key=lambda g:g.centroid.x);dx=x-L.bounds[0];o+=put(lg[0],dx,dy,RD)+put(lg[1],dx+9,dy,RD);mid.append((x,w[0]+9));x+=w[0]+9+gap
    dx=x-L.bounds[0];o+=put(L,dx,dy,'#000')+ring(F0.pos[hip]+[dx,dy]);mid.append((x,w[0]));x+=w[0]+gap
    dx=x-Y.bounds[0];o+=put(Y.difference(L).buffer(.15).intersection(Y),dx,dy,RD)+put(L,dx,dy,'#000')+ring(F0.pos[sho]+[dx,dy]);mid.append((x,w[1]));x+=w[1]+gap
    dx=x-F0.b[0];o+=put(top,dx,dy,RD)+put(Y,dx,dy,'#000')+ring(F0.pos[sho]+[dx,dy]);mid.append((x,w[2]))
    y=base+19
    for (a,b),s in zip(mid,('2 × 2','4','7','56')): o+=txt(a+b/2,y,s,15,'Inter Display',900,'middle',RD if '×' in s else '#000',track=-.045)
    # the first primes
    yp=212;X=np.linspace(46,192,12)
    for k,p in enumerate((2,3,5,7,11,13,17,19,23,29,31,37)):
        c=RD if p==7 else '#000';o+=txt(X[k],yp,str(p),7.2,'Inter Display',900,'middle',c,track=-.03)+txt(X[k],yp+5.6,str(k+1),3.3,'Inter',600,'middle',c)
    o+=txt(14,yp,'The primes',4.2,'Inter Display',800,track=-.02)+txt(14,yp+5.6,'in order',3.3,'Inter',600)+f'<path d="M14 {yp+1.8}H196" stroke="#000" stroke-width=".3"/>'
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:46pt">Two moves make every drawing.</h1>'
    c=lambda k,wd,s:f'<div class="t" style="left:{mid[k][0]+mid[k][1]/2-wd/2:.1f}mm;top:{y+4}mm;width:{wd}mm;font-size:9.6pt;line-height:1.36;text-align:center">{s}</div>'
    t+=c(0,40,'One straight line is&nbsp;2.')+c(1,38,'<b>Join</b> drawings at one point, and multiply.')+c(2,44,'<b>Hang</b> it on a line, and 4 becomes the 4th prime.')+c(3,48,'<b>Join</b> two arms and a head:<br>7 × 2 × 2 × 2.')
    a='''<b>Abstract.</b> In 1968 David Matula showed that every whole number from 1 up can be read as a tree. Read as drawings, made of lines that branch but never close, the trees give every number one drawing, and every such drawing a number from each point you can hold it by. We counted 78,636 tracings of rock carvings and paintings this way. For 26,293 of them, from 37 countries, most ways of counting gave the same number. Twelve drawings make half of these figures. All 25 drawings with up to six lines have been found on rocks, and of the first hundred numbers only 80, 96 and 99 are missing. Numbers that end in 5 or 0 are rare, because they need a line that bends twice, and limbs almost never do. The exception is the goats of the upper Indus, with up to eleven bends in one horn. The same number is a goat in Armenia and a person in Pakistan. Form comes first. What it is called comes after.'''
    t+=f'<div class="t" style="left:14mm;top:235mm;width:182mm;font-size:9.8pt;line-height:1.44;columns:2;column-gap:8mm">{a}</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(2,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','2'])
