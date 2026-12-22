"""Which tracing stands in which figure of the paper, by its identifier in the Petroglyf database. Draws every figure and writes down what it draws. usage: figurar.py <out.csv>"""
import sys,csv,pickle,runpy;sys.path.insert(0,'work')
import draw
class Seen(dict):
    def __getitem__(s,k): s.now[k]=1;return dict.__getitem__(s,k)
P=draw._P=Seen(pickle.load(open('work/paths.pkl','rb')));out=sys.argv[1];R=[]
for n,f in ((17,'plate'),(0,'cover'),(1,'people'),(2,'rule'),(3,'card'),(4,'dice'),(5,'wheel'),(6,'six'),(7,'count'),(8,'curves'),(9,'roads'),(10,'forget'),(11,'goats'),(12,'triangle'),(13,'hand'),(14,'later'),(15,'villas'),(16,'scale'),(18,'end')):
    P.now={};sys.argv=[f];runpy.run_path(f'work/fig_{f}.py',run_name='__main__');R+=[(n,k) for k in P.now];print(n,f,len(P.now),flush=True)
w=csv.writer(open(out,'w',newline=''),lineterminator='\n');w.writerow(('figure','id'));w.writerows(('title page' if n==0 else n,k) for n,k in sorted(R,key=lambda r:r[0]))
