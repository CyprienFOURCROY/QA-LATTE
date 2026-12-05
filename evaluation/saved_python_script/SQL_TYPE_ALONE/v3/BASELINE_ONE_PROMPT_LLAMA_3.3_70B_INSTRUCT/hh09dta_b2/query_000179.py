import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_portad = df_portad.groupby('ent')['edad'].max().reset_index()
    df_portad = df_portad.sort_values(by='edad', ascending=False).head(5)
    return df_portad