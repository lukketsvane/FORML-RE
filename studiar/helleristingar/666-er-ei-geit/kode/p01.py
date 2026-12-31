from svg import *
def goat(F):
    """the goat in black, everything on the horn side of the neck joint in red"""
    u=max(heldat(F.r,666),key=lambda a:len(F.A[a]));Q=parts(F,u);red=[];p=F.pos[u]
    for v,g in Q:
        n=int(PR[number(held(F.A,v,u))-1])
        if n!=37: red.append(g)
    return Q,red,p
def cover():
    F=Fig(5090,14,18,182,150,.5,1,N=2400,sig=1.6);G=unary_union([g.buffer(.12) for v,g in parts(F,max(heldat(F.r,666),key=lambda a:len(F.A[a]))) if int(PR[number(held(F.A,v,max(heldat(F.r,666),key=lambda a:len(F.A[a]))))-1])!=37]).intersection(F.g)
    o=F.body()+f'<path d="{d_of(G)}" fill="{RD}" fill-rule="evenodd"/>'
    yb=F.b[3]+.3;o+=f'<rect x="14" y="{yb:.2f}" width="182" height="2.2"/>'
    o+=txt(10.4,yb+74.6,'666',95.4,track=-.012)
    o+=txt(12.6,yb+99.4,'is a goat.',27.5,track=-.035)
    t=f'''<div class="t lead" style="left:15mm;top:{yb+106.5:.1f}mm;width:122mm">Every whole number is a drawing, and thousands of them are on rocks.</div><div class="t" style="right:14mm;top:{yb+107:.1f}mm;text-align:right;font:700 10pt/1.4 'Inter Display'">Iver Raknes Finne<br><span style="font-weight:500">December 2026</span></div>'''
    return o,t
if __name__=='__main__':
    o,t=cover();html([(1,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1','1'])
