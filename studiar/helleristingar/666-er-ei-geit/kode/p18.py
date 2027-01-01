"""this is a llama"""
from svg import *
def page():
    F=Fig(80894,14,16,182,196,.5,1,N=2400);yb=F.b[3]+.35;o=F.body()+f'<rect x="14" y="{yb:.2f}" width="182" height="2.1"/>'+txt(12.8,yb+37,'This is a llama.',28.2,track=-.035)
    t=f'<div class="t lead" style="left:14mm;top:{yb+45:.1f}mm;width:180mm;font-size:13.6pt;line-height:1.36">One of four carved in a rock at Puerta de Rinconada, Argentina. The two strokes at the top are its head. Its number is 182, like the ship, the horse, the ibex and the person.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(18,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','18'])
