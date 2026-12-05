import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df = df_ah.merge(df_portad[['folio', 'ls', 'edad']], on=['folio', 'ls'], how='left')
    avg_age_motor = df.loc[df['ah03d'] == 1, 'edad'].mean()
    df_filtered = df.loc[(df['ah03a'] == 1) & (df['edad'] > avg_age_motor)]
    df_top10 = df_filtered[['folio', 'ls', 'edad']].sort_values('edad', ascending=False).head(10)
    return df_top10