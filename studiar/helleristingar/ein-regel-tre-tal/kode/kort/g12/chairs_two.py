"""The new chairs with six limbs, made before 1925 and since, and the one line. As the plates on pages 16 and 17. usage: chairs_two.py -> v11/figs/chairs_two.pdf"""
import sys;sys.path[:0]=['work','v11','g12']
import warnings;warnings.filterwarnings('ignore')
from chairs_second import load
from reasons import strips
if __name__=='__main__':
    d=load('work/chairs9.pkl','ext/museum/cut');d=d[d.k==6];strips('chairs_two',[('Made before 1925',d[~d.new],.75,33),('Made since 1925',d[d.new],.85,19.5)],6/7,word='six in seven')
