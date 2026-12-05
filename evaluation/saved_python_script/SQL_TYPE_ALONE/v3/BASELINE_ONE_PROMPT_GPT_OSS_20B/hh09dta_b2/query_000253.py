import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]
    df = df_portad.merge(df_crh[['folio', 'crh02_1']], on='folio', how='inner')
    df = df.merge(df_in[['folio', 'in03d']], on='folio', how='inner')
    df_filtered = df[(df['ent'] == 20) & (df['crh02_1'] == 1) & (df['in03d'] == 3)]
    result = df_filtered[['folio', 'edad']].sort_values('edad').head(5).reset_index(drop=True)
    return result