import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_portad = df_portad[df_portad['edad'] > 0]
    max_ages = df_portad.groupby('ent')['edad'].max().reset_index()
    max_ages = max_ages.sort_values(by='edad', ascending=False).head(5)
    return max_ages