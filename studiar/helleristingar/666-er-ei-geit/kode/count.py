import sys;S=__file__.rsplit('/',2)[0]+'/';sys.path[:0]=[S+'kode']
from matula import *
import pickle,collections,pandas as pd
BAD={59926,1011,99147,99188,99150,78177,90974,86502,73605,88082,97295,50106,85956,91911,96973,96826,96787,96984,99151,99116,99145,7571,16066,16995,11088,13653,17967,8810,7400,10246,15658}
D=pd.read_parquet(S+'work/D.parquet',columns=['id','country','region','site','family','mclass','title','dup','technique','continent','lat','lon'])
code=pickle.load(open(S+'tal/code.pkl','rb'))
