"""Brings the photographs of the chosen chairs. usage: fetch.py museum..."""
import sys,os,time,urllib.request;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from choose import choose
D='ext/museum/img/';UA={'User-Agent':'Mozilla/5.0 (research script)'}
def one(x):
    f=D+f"{x['museum']}_{x['id']}.jpg"
    if os.path.exists(f): return 1
    for t in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(urllib.request.quote(x['img'],safe=':/?=&%,!'),headers=UA),timeout=60).read()
            if len(b)>2000: open(f+'.part','wb').write(b);os.rename(f+'.part',f);return 1
        except Exception as e: err=str(e);time.sleep(1+2*t)
    return 0
if __name__=='__main__':
    o=[x for x in choose()[0] if x['museum'] in sys.argv[1:]]
    with ThreadPoolExecutor(6) as p: r=list(p.map(one,o))
    print(sys.argv[1:],'wanted',len(o),'got',sum(r))
