"""a ring has no number; cut it and it is a ship"""
from svg import *
SUN={int(k):v for k,v in json.load(open(S+'kode/sun.json')).items()}     # sun: Modoc lava beds, California; crown and ship: Brastad, Sweden. outlines smoothed within a third of a pixel of the scan
SHIP=[('392,498',23518)]
def shape_(i,cx,top,w,color='#000'):
    P=[np.array(p) for p in SUN[i]];v=np.vstack(P);lo,hi=v.min(0),v.max(0);s=w/(hi-lo)[0];return f'<path d="{"".join(pl((p-lo)*s+[cx-w/2,top])+"Z" for p in P)}" fill="{color}" fill-rule="evenodd"/>'
def page():
    o=''
    for i,top,w,c in ((84445,41,91,'#000'),(3664,130.5,143,RD),(23518,201,184,'#000')): o+=shape_(i,105,top,w,c)
    o+=txt(12.8,258.5,SHIP[0][0],7,track=-.045)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:54pt">Cut the sun. It is a ship.</h1>'
    t+='<p class="t" style="left:13mm;top:263.6mm;width:80mm;font:700 14.5pt/1.18 Inter Display;letter-spacing:-.012em">From above, a crown is a sun.<br>Cut open, it is a ship.</p>'
    t+='<div class="t" style="left:102mm;top:253.6mm;width:96mm;font-size:9pt;line-height:1.42">A ring has no number. The two moves never close a line, and a line that runs into itself has no end to count from. Cut it in one place and it has. This sun has seven rays. Cut open between two of them, it is 392,498. The ship has seven strokes, and it is 392,498 too. The sun is from the Modoc lava beds in California, the crown and the ship are from Brastad in Sweden.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(22,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.3','22'])
