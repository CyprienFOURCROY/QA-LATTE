import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    # Merge on household ID
    df = df_portad.merge(df_in[['folio', 'in02a10']], on='folio', how='inner')
    # Compute average age for households with in02a10 > 0
    avg_age = df.loc[df['in02a10'] > 0, 'edad'].mean()
    # Filter for Oaxaca (ent == 20) and age > avg_age
    result = df.loc[(df['ent'] == 20) & (df['edad'] > avg_age), ['folio', 'edad', 'ent']]
    return result.reset_index(drop=True)