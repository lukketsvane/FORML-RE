"""the drawing of every number from 1 to 10,000"""
import sys,pickle;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from matula import *
pickle.dump({n:free(graph(tree(n))) for n in range(1,10001)},open(S+'tal/code.pkl','wb'))
