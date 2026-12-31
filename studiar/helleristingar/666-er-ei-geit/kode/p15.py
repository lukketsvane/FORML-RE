"""the goat of Thalpan whose number nobody knows: the primes climb along the horn, one for every bend"""
from svg import *
from hornbend import limbs,bends
# a line with n bends, held at one end, is the prime number P[n]; every prime is the one whose place among the primes is the number before it (OEIS A007097, which ends with 22 bends)
P_=[2,3,5,11,31,127,709,5381,52711,648391,9737333,174440041,3657500101,88362852307,2428095424619,75063692618249,2586559730396077,98552043847093519,4123221751654370051,188272405179937051081,9332039515881088707361,499720579610303128776791,28785866289100396890228041]
GO=38308
def marks(i=GO,X=20.):
    """the two horns, right one first: middle line and the points where it turns, from the head out, in the frame of the figure (longest side 1)"""
    f=S+f'heft/cache/horns_{i}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    g,P,D,k,oo,L,G=limbs(i,H=2600);o=[]
    for l,w in L[:2]:
        q=P[w];hw=np.median([D[int(y),int(x)] for x,y in q]);z,B,_=bends(q,hw,X=X);o.append((z[::-1]/k+oo,np.array([p for p,_ in B][::-1])/k+oo))
    o.sort(key=lambda t:-t[0][0][0]);pickle.dump(o,open(f,'wb'));return o
KNOWN='1,776,891,233';NEXT=KNOWN+',???'*6                                    # the next prime has 28 digits; its first ones follow from Riemann's formula, see tal.py
def page():
    F=Fig(GO,13,11,200,275,0,1,N=2400,sig=1.6);H=marks();T=lambda q:F.T(np.asarray(q));o=F.body();z,B=H[0];b=T(B);x0=66.5
    for n,(x,y) in enumerate(b,1):
        k=n<len(P_);s=f'{P_[n]:,}' if k else NEXT;o+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1" fill="{RD}"/><path d="M{x+1.7:.2f} {y:.2f}H{x0-1.6:.2f}" stroke="{RD}" stroke-width=".22"/>'+txt(x0,y+(1.4 if k else 2.35),s,3.9 if k else 6.6,weight=800,color='#000' if k else RD,track=None if k else .02,extra='' if k else 'style="font-kerning:none"')
    t='<h1 class="t" style="left:101.5mm;top:141mm;width:104mm;font-size:46pt;line-height:.98">Nobody<br>knows<br>this goat’s<br>number.</h1>'
    t+='<div class="t" style="left:103mm;top:213mm;width:95mm;font-size:10pt;line-height:1.42"><p>Climb the horn. While it is straight it is 2. With one bend it is 3, which is the 2nd prime. With two it is 5, the 3rd prime. With three it is 11, the 5th. Every new bend takes the prime that has the last number as its place in the row.</p><p style="margin-top:2.2mm">The prime for 22 bends was worked out in 2016, and there the list stops. This horn has at least 23 waves. We can work out how its number begins. How it ends, nobody seems to know.</p><p style="margin-top:2.2mm">By our limit of 60 degrees most of these waves are only ripples. Here we let every wave count. The goat is on a rock at Thalpan, by the upper Indus in Pakistan.</p></div>'
    return o,t
if __name__=='__main__':
    H=marks();print([len(b) for _,b in H]);o,t=page();html([(15,o,t)],'heft/t.html');subprocess.run(['node',S+'kode/shot.js',S+'heft/t.html',S+'heft/pages/t','1.3','15'])
