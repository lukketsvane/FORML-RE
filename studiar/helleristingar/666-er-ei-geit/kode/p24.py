"""back cover: have you seen 96?"""
from svg import *
def arm(x,y,s):
    """ours: five straight fingers on an arm with one elbow. (x, y) is the knuckle, s the length of the lower arm"""
    P=lambda a,r,o=(0,0): (o[0]+r*np.cos(np.radians(a)),o[1]-r*np.sin(np.radians(a)))
    e=P(192,1.);sh=P(-101,.98,e);U=[LineString([(0,0),e,sh]).buffer(.098,24,join_style=1)]
    for a,r in ((74,.46),(38,.60),(10,.66),(-15,.61),(-41,.50)): U.append(LineString([(0,0),P(a,r)]).buffer(.066,24))
    g=unary_union(U).buffer(.05,24).buffer(-.10,24).buffer(.05,24);return af.translate(af.scale(g,s,s,origin=(0,0)),x,y)
def page():
    o='';A=Fig(66711,14,17,74,37,0,1,N=2400,sig=1.6);B=Fig(72640,112,17,84,37,0,1,N=2400,sig=1.5);o+=A.body()+B.body()
    o+=txt(13.4,68,'64',11,track=-.05)+txt(14.1,73.4,'five fingers, straight arm',3.3,'Inter',600)+txt(111.4,68,'48',11,track=-.05)+txt(112.1,73.4,'four fingers, bent arm',3.3,'Inter',600)
    g=arm(111,120.5,71);o+=f'<path d="{d_of(g)}" fill="{RD}"/>'
    t='<h1 class="t" style="left:12.6mm;top:214mm;width:190mm;font-size:63pt">Have you seen 96?</h1>'
    t+='<div class="t lead" style="left:14mm;top:243mm;width:180mm;font-size:13.6pt;line-height:1.36">It is an arm with a bent elbow and five fingers. We looked through 78,636 tracings of rock art and did not find it. You are holding this page with two.</div>'
    t+='<div class="t" style="left:14mm;top:272mm;width:180mm;font-size:9.6pt;line-height:1.4">Two more are missing below one hundred: 80 and 99. The red arm is ours.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(24,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','24'])
