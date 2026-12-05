import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df = df_ah.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    df_dfdf = df[(df['ent'] == 9) & (df['ah03a'] == 1)]
    avg_value = df_dfdf['ah04a_2'].mean()
    result = df[(df['ent'] == 20) & (df['ah03a'] == 1) & (df['ah04a_2'] > avg_value)]
    return result[['folio', 'ent', 'ah04a_2']].rename(columns={'folio': 'Household ID', 'ent': 'State', 'ah04a_2': 'Value living house'})