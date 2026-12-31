"""the shell with 95 rooms over the middle spread, eight of them empty"""
from svg import *
import math
from shapely.prepared import prep
from matplotlib.textpath import TextPath
import matplotlib.font_manager as fm
from shell import Shell
from approved import NM as _n;NM=[m for n in range(1,10) for m in _n[n]]
_I=os.environ.get('FONT','/usr/share/fonts/opentype/inter')+'/';XB=fm.FontProperties(fname=_I+'InterDisplay-ExtraBold.otf')
EMPTY={80,96,99,160,170,192,289,323}
ROOM={1:37632,2:97616,3:40402,5:62050,7:86738,9:1662,12:46146,16:61060,15:25253,18:94343,20:85322,24:37976,28:2992,32:82658,25:94165,27:3976,30:62047,35:98137,36:73300,40:64385,42:88432,48:31732,49:26658,56:86463,64:93279,45:24509,50:65404,54:85637,55:93950,60:31918,63:56977,65:94033,70:97318,72:47307,75:43513,77:52181,78:77590,84:86183,91:77667,98:73645,104:41055,112:98225,119:74262,128:40105,133:78226,152:60395,81:95699,90:55869,100:41666,105:40244,110:36104,117:77624,121:72780,126:50758,130:40819,132:31798,140:39670,143:93045,144:23335,147:60734,154:43911,156:4329,168:97329,169:95541,171:44588,176:67799,182:87285,187:60442,196:88725,204:50214,208:53900,224:41806,228:91026,238:26634,256:88607,266:77140,272:29987,304:48394,361:93853,88:34762,108:72647,120:64674,153:67884,190:86269,209:93863,221:56945,247:60112}
assert set(ROOM)|EMPTY==set(NM) and not set(ROOM)&EMPTY and len(NM)==95
PAINTED=None
_e=TextPath((0,0),'0123456789',size=1000,prop=XB).get_extents()
def tw(s,h): return TextPath((0,0),s,size=1000,prop=XB).get_extents().width*h/_e.height     # h: height of the digits
LOW=1.35/155                                                                  # no number is lower than this, 1.35 mm in print
def solve(sh,bow=.12,mg=.07,num=.092,gap=.05):
    """largest size and best place for every figure; computed once in the shell's own measure (R=1, y down)"""
    f=S+'heft/cache/shell10.pkl';key=(sh.W,sh.per,sh.end,sh.turn,tuple(sorted(ROOM.items())),bow,mg,num,LOW)
    if os.path.exists(f):
        k,o_=pickle.load(open(f,'rb'))
        if k==key: return o_
    from shell import fit
    flip=lambda g:af.scale(g,1,-1,origin=(0,0));o={}
    for k in range(1,sh.n+1):
        n=NM[k];t=sh.r(k)*(1-1/sh.W);cell=flip(sh.cell(k,bow))
        if n in EMPTY: o[n]=(None,cell);continue
        h=max(t*num,LOW);w=tw(str(n),h);P_=prep(cell.buffer(-t*gap));x0,y0,x1,y1=cell.bounds;r=sh.r(k-1);A=sh.ang(k-1);C=np.array([r*np.cos(A),-r*np.sin(A)]);best=(9,None)
        for x in np.linspace(x0,x1,44):
            for y in np.linspace(y0,y1,44):
                d=np.hypot(x-C[0],y-C[1])
                if d<best[0] and P_.contains(sbox(x-w/2,y-h/2,x+w/2,y+h/2)): best=(d,(x,y))
        q=best[1];lab=sbox(q[0]-w/2,q[1]-h/2,q[0]+w/2,q[1]+h/2).buffer(t*.04);G=rec(ROOM[n])['g'];b,c=fit(G,cell,t*mg,t*1.35,lab);o[n]=((b,c,q,h),cell)
    pickle.dump((key,o),open(f,'wb'));return o
def draw(sh,cx,cy,R,bow=.12,ww=.011,sw=.0034):
    o='';J=solve(sh,bow);T=lambda g:af.translate(af.scale(g,R,R,origin=(0,0)),cx,cy);w_='';lab=''
    for k in range(1,sh.n+1):
        n=NM[k];s,cell=J[n];t=sh.r(k)*(1-1/sh.W)
        if s is None:
            o+=f'<path d="{d_of(T(cell),3)}" fill="{RD}"/>';p=np.array(cell.centroid.coords[0])*R+[cx,cy];z=t*.25*R;lab+=txt(p[0],p[1]+z*.36,str(n),z,'Inter Display',900,'middle','#fff',track=-.03);continue
        b,c,q,h=s;g=rec(ROOM[n])['g'];g=af.translate(af.scale(g,b[0],b[0],origin=(0,0)),b[1]-c[0]*b[0],b[2]-c[1]*b[0]);o+=f'<path d="{d_of(T(g),3)}" fill="#000" fill-rule="evenodd"/>'
        z=h*R/.727;lab+=txt(q[0]*R+cx,q[1]*R+cy+h*R/2,str(n),z,'Inter Display',800,'middle',track=-.02)
    F=lambda p:np.asarray(p)*[R,-R]+[cx,cy]
    for k in range(0,sh.n+1): w_+=f'<path d="{pl(F(sh.septum(k,bow)),3)}" fill="none" stroke="#000" stroke-width="{sw*sh.r(k)*R:.3f}"/>'
    def wall(k0,k1,inner=False):
        P_=sh.inner(k0,k1,12) if inner else sh.wall(k0,k1,12);K=np.linspace(k0,k1,len(P_));u=P_/np.hypot(*P_.T)[:,None];w=(ww*np.array([sh.r(k) for k in K])/(sh.W if inner else 1))[:,None]/2
        return f'<path d="{pl(F(np.vstack([P_+u*w,(P_-u*w)[::-1]])),3)}Z" fill="#000"/>'
    w_+=wall(0,sh.n)+wall(0,sh.per,True)
    g=rec(37632)['g'];b=g.bounds;s=sh.r(0)/sh.W*2*.86*R;g=af.translate(af.scale(g,s,s,origin=(0,0)),cx-s*(b[0]+b[2])/2,cy-s*(b[1]+b[3])/2);o+=f'<path d="{d_of(g,3)}" fill="#000"/>'+txt(cx,cy+s*.13,'1',s*.36,'Inter Display',900,'middle','#fff')
    return o+w_+lab
def spread(end=75,turn=1,cx=269,cy=157.5,R=155):
    sh=Shell(1.45,.9,1.,np.radians(end),turn);P_=np.vstack([sh.wall(94-sh.per,94,20)])*[R,-R]+[cx,cy];print('shell from',P_.min(0).round(1),'to',P_.max(0).round(1))
    o=draw(sh,cx,cy,R);L=''
    # what is wanted: the eight drawings themselves
    x0,y0,cw,ch=14,163,31.5,57
    for j,n in enumerate(sorted(EMPTY)):
        x=x0+(j%4)*cw;y=y0+(j//4)*ch;q,_=rule(n,x,y,26,37,color=RD,lw=2.1,dot=.01,ax=0,ay=1);L+=q+txt(x-.4,y+46.4,str(n),7.4,'Inter Display',900,track=-.045)
    t='<h1 class="t" style="left:12.6mm;top:13mm;width:150mm;font-size:60pt">Eight<br>empty<br>rooms.</h1>'
    t+='<div class="t" style="left:14mm;top:81mm;width:114mm;font-size:12.2pt;line-height:1.38"><p>There are exactly 95 ways to join up to eight straight lines without closing a ring. Here is a room for each, from the dot in the middle and out. The fewer lines, the further in.</p><p>In 87 of them sits a figure from a rock, and all 25 drawings with up to six lines are there. Eight rooms are empty. We have been through 78,636 tracings and found nobody to move in.</p></div>'
    t+='<h2 class="t r" style="left:13.6mm;top:148mm;font-size:22pt">Wanted</h2>'
    t+='<div class="t" style="left:14mm;top:277mm;width:114mm;font-size:9.6pt;line-height:1.42">Six of the eight need a line that bends at least twice. The other two are stars with a single bent ray.</div>'
    return (o+L,t),(f'<g transform="translate(-210 0)">{o}</g>','')
if __name__=='__main__':
    a=[float(x) for x in sys.argv[1:]] if len(sys.argv)>1 else []
    t0=__import__('time').time();(a_,t1),(b_,t2)=spread(*a);print('seconds',round(__import__('time').time()-t0,1));html([(10,a_,t1),(11,b_,t2)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1','10','11'])
    from PIL import Image
    A,B=[Image.open(S+f'heft/pages/t{k}.png') for k in (10,11)];I=Image.new('RGB',(A.width+B.width,A.height));I.paste(A,(0,0));I.paste(B,(A.width,0));I.save(S+'heft/pages/spread10.png');print(I.size)
