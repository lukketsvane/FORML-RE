"""H is a dog: the capital letters among the drawings, and what it means for design"""
from svg import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
LET=[('I',2,97616,'a stroke'),('L',3,31474,'a hook'),('Z',5,62050,'a swan'),('T',7,500,'a person'),('W',9,39166,'a snake'),('F',12,46146,'an animal'),('X',16,85641,'a person'),('E',18,94343,'a trident'),('H',28,2992,'a dog')]
_f=TTFont(os.environ.get('FONT','/usr/share/fonts/opentype/inter')+'/InterDisplay-Black.otf');_g=_f.getGlyphSet();_c=_f.getBestCmap()
def glyph(ch,x,y,h,color=RD,center=None):
    """a letter with cap height h, foot on y"""
    p=SVGPathPen(_g);b=BoundsPen(_g);_g[_c[ord(ch)]].draw(p);_g[_c[ord(ch)]].draw(b);k=h/_f['OS/2'].sCapHeight;x0,_,x1,_=b.bounds;X=x-x0*k if center is None else center-(x0+x1)/2*k
    return f'<path transform="translate({X:.3f} {y:.3f}) scale({k:.6f} {-k:.6f})" d="{p.getCommands()}" fill="{color}"/>'
def page():
    o='';x0,y0,cw,ch=14,68,62.5,53
    for k,(l,n,i,s) in enumerate(LET):
        x=x0+(k%3)*cw;y=y0+(k//3)*ch;F=Fig(i,x+(29 if l!='W' else 31),y,29 if l!='W' else 27,34,0,1);o+=F.body()+F.lines(w=.75)+glyph(l,x,y+34,20)
        assert n in {number(held(F.A,u)) for u in F.A},(l,i)
        o+=txt(x-.3,y+42.4,str(n),6.4,'Inter Display',900,track=-.04)+txt(x+29,y+42.4,s,3.5,'Inter',600)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:190mm;font-size:60pt">H is a dog.</h1>'
    t+='<div class="t lead" style="left:14mm;top:41mm;width:182mm;font-size:13pt;line-height:1.36">Nineteen of our capital letters never close a ring, so they have numbers too. They need only nine drawings, here with their lowest numbers, and one figure in three on the rocks is one of the nine. The dot on the i is 1.</div>'
    t+='<h2 class="t" style="left:13.6mm;top:232mm;font-size:22pt">Form comes first.</h2>'
    t+='<div class="t" style="left:14mm;top:244.5mm;width:87mm;font-size:9.6pt;line-height:1.42">The dog is not an H, and the H is not a dog. The drawing was there for both of them, the way 28 is there for anyone who counts. What it is for and what it is called are decided afterwards, and can be decided again.</div>'
    t+='<div class="t" style="left:109mm;top:244.5mm;width:87mm;font-size:9.6pt;line-height:1.42">In 1966 David Raup showed that four numbers are enough to draw almost any coiled shell, and that nature has used only a corner of what they allow. For the way lines hang together, one number is enough. Add one to it and the next drawing is there, whether anybody has used it or not.</div>'
    return o,t
if __name__=='__main__':
    o,t=page();html([(19,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.2','19'])
