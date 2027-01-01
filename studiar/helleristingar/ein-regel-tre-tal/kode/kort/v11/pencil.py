"""The page to draw on: the runner without the sixth limb, as large as the numbered one and in the same place. The same page once more, with the seven places."""
import sys;sys.path[:0]=['work','v11']
import warnings;warnings.filterwarnings('ignore')
from fig_runner import *
fig,ax,f=runner('pencil',less);fig.savefig('v11/figs/pencil.pdf');fig.savefig('v11/figs/pencil.png',dpi=60)
