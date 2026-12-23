"""size and line with both halves together: the numbers in the text"""
import sys;src=open('deep/size/facts_size.py').read().replace("d=table(0);d.to_parquet('deep/size/t0.parquet')","d=pd.concat([table(0),table(1)],ignore_index=True);d.to_parquet('deep/size/t_both.parquet')");assert 't_both' in src;exec(src)
