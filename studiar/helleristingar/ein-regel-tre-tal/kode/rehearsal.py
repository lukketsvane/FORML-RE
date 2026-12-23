"""The drawings for the rehearsal of prediction 9 on the first half: the animals among the sketches already read (drawings 1 to 60)."""
import pandas as pd
S=pd.read_parquet('work/o_sketch.parquet');S[S.set.isin(set(pd.read_parquet('work/o_fresh1.parquet').set))].to_parquet('work/o_fresh0.parquet')
