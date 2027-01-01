"""you are 56: poses and their numbers, and how to find a number"""
from svg import *
POSE=[(7,500,'Stand with your legs apart.'),(56,44611,'Hold out your arms.'),(104,70763,'Take a step.'),(84,55803,'Put a hand on your hip.'),(126,50758,'Raise both arms.'),(196,88725,'Pick up a bow.'),(276,27425,'Run.'),(666,50987,'Dance.')]
def page():
    o='';x0,y0,cw,ch=14,45,46.8,69
    for k,(n,i,s) in enumerate(POSE):
        x=x0+(k%4)*cw;y=y0+(k//4)*ch;F=Fig(i,x,y,41,47,0,1);o+=F.body()+txt(x-.4,y+57.2,str(n),10.4,track=-.05)+txt(x,y+61.8,s,2.95,'Inter',600)
    # one worked out
    yb=194;F=Fig(50758,16,yb,58,66,0,1);o+=F.body('#d9d9d9')+F.lines(w=1.);J=[u for u in F.A if len(F.A[u])>2];sh=min(J,key=lambda u:F.pos[u][1]);hp=max(J,key=lambda u:F.pos[u][1]);a,b=F.pos[sh],F.pos[hp]
    o+=F.ring(u=sh,r=1.4,w=.75,color='#000')+F.ring(u=hp,r=1.4,w=.75,color='#000');q=lambda x,y,s,z=5.4,an='middle',c=RD: txt(x,y,s,z,'Inter Display',900,an,c,track=-.03);assert number(held(F.A,sh))==126
    o+=q(F.b[0]-1.4,a[1]-6,'3',an='end')+q(F.b[2]+1.4,a[1]-6,'3',an='start')+q(a[0]+6.5,a[1]-9,'2')+q(a[0]-4.6,(a[1]+b[1])/2+2,'7')+q(b[0]-15,b[1]+15,'2')+q(b[0]+18.5,b[1]+13,'2')
    o+=q(b[0]+5,b[1]+1.8,'4',5.4,'start','#000')+q(a[0]+5,a[1]+7.4,'126',5.4,'start','#000')
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">You are 56.</h1>'
    t+='<h2 class="t" style="left:88.6mm;top:192mm;width:108mm;font-size:22pt">How to find a number</h2>'
    t+='<div class="t" style="left:89mm;top:204mm;width:107mm;font-size:9.8pt;line-height:1.42"><p>Work from the tips and in. A tip is <b>1</b>.</p><p>A line looks at the number at its far end and takes the prime with that number. With a tip there it is the 1st prime, <b class="r">2</b>. Each bend on the way takes a prime once more: with one bend it is the 2nd, <b class="r">3</b>, with two bends the 3rd, <b class="r">5</b>.</p><p>Where lines meet, <b>multiply</b>. The two legs make 2&nbsp;×&nbsp;2&nbsp;=&nbsp;4. The back turns 4 into the fourth prime, <b class="r">7</b>. At the shoulders, 2&nbsp;×&nbsp;3&nbsp;×&nbsp;3&nbsp;×&nbsp;7&nbsp;=&nbsp;126.</p></div>'
    P=[1,2,3,4,5,6,7,8,9,10,12,16];x=14.;w=182/len(P)
    for k,n in enumerate(P): o+=txt(14+w*k,274.5,str(n),4.6,'Inter Display',800,track=-.02)+txt(14+w*k,281,str(int(PR[n-1])),4.6,'Inter Display',900,color=RD,track=-.02)
    o+=txt(14,267.4,'The number at the far end of a line, and the prime it becomes:',2.9,'Inter',500)
    o+=f'<path d="M14 276.1H196" stroke="#000" stroke-width=".25"/>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(20,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','20'])
