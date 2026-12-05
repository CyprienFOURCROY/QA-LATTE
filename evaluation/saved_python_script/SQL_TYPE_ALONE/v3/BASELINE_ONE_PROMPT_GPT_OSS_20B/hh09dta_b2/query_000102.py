import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df = pd.merge(df_portad, df_crh, on='folio', how='inner')
    df = df[(df['ent'] == 20) & (df['crh02_1'] == 1) & (df['crh04_2'] > 0)]
    avg = df['crh04_2'].mean()
    df = df[df['crh04_2'] > avg]
    df = df.sort_values('crh04_2', ascending=False)
    result = df[['folio', 'crh04_2']].rename(columns={'folio': 'Household ID', 'crh04_2': 'Value pesos total debts + interests'})
    return result