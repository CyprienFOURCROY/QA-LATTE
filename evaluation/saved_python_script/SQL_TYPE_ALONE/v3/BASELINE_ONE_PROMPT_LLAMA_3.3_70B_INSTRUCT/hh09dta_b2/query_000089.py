import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_portad = df_portad[df_portad['rel'] == 20]
    avg_age = df_portad.groupby('ent')['edad'].mean().reset_index()
    avg_age = avg_age.sort_values(by='edad', ascending=False)
    return avg_age