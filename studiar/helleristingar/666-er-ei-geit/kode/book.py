"""all pages in order. usage: book.py [page ...] renders only those"""
import sys;ARG=[int(a) for a in sys.argv[1:]];sys.argv=['x']
from svg import *
import importlib
ORDER=[1,2,3,4,5,6,8,9,10,12,13,14,15,16,17,18,19,20,21,22,23,24]
def build(only=None):
    P=[]
    for n in ORDER:
        if only and n not in only and not(n in(6,10) and n+1 in only): continue
        if not os.path.exists(S+f'kode/p{n:02d}.py'): print('missing page',n);continue
        m=importlib.import_module(f'p{n:02d}')
        if n in(6,10):
            a,b=m.spread();P+=[(n,*a),(n+1,*b)]
        else:
            o,t=m.cover() if n==1 else m.page();P.append((n,o,t))
    return P
if __name__=='__main__':
    P=build(ARG or None);html(P,'heft/book.html');print('pages',[n for n,_,_ in P]);subprocess.run(['node',S+'kode/shot.js',S+'heft/book.html',S+'heft/out/b','2',*[str(n) for n,_,_ in P]])
    if not ARG:
        import pypdf
        pdf=S+'heft/out/666-is-a-goat.pdf';subprocess.run(['node',S+'kode/pdf.js',S+'heft/book.html',pdf],check=True)
        w=pypdf.PdfWriter(clone_from=pdf);w.add_metadata({'/Title':'666 is a goat','/Author':'Iver Raknes Finne'});w.write(pdf);print('pdf pages',len(w.pages),os.path.getsize(pdf)//1000,'kB')
