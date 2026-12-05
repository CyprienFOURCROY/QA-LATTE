import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]

    df_vlh = df_vlh[df_vlh['vlh08a'] == 1]
    df_su = df_su[df_su['su01'] == 1]

    df = pd.merge(df_vlh, df_portad, on='folio')
    df = pd.merge(df, df_su, on='folio')

    df = df.groupby('ent')['edad'].mean().reset_index()
    df = df.sort_values(by='edad', ascending=False).head(3)

    return df