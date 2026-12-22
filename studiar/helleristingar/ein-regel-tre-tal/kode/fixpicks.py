"""The carvings chosen by eye from the candidate sheets, as ids."""
import sys,json;sys.path.insert(0,'work')
from pick import *
T="0:3 1:2 2:0 3:5 4:0 5:1 6:2 7:9 8:2 9:4 10:3 11:2 12:5 13:7 14:6 15:1 16:4 17:9 18:8 19:6 20:1 21:8 22:0 23:5 24:2 25:2 26:0 27:1 28:3 29:2 30:5 31:2 32:3 33:9 34:0 35:1 36:6 37:4 38:1 39:6 40:6 41:2 42:0 43:0 44:0 45:6 46:2 47:2 48:0 49:5 50:0 51:2 52:2 53:3 54:5 55:1 56:0 57:0 58:1 59:0 60:1 61:3 62:1 63:1 64:3 65:4 66:3 67:3 68:0 69:0 70:3 71:3 72:0 73:0 74:0 75:0 76:0 77:1 78:0"
U=table();F=[(k,j,c) for k in range(4,13) for j,c in enumerate(forms(k,True))];o={}
for t in T.split():
    r,c=map(int,t.split(':'));k,j,f=F[r];q=U[(U.k_t33==k)&(U.cub_t33==f)].sort_values('score',ascending=False);q=q.drop_duplicates('sitekey' if 'sitekey' in q else 'site').head(12);o[f'{k}.{j}']=int(q.iloc[c].i)
o['12.34']=48741;o['12.35']=54293;json.dump(o,open('work/plate_fix.json','w'));print(len(o))
