import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    merged = df_crh.merge(df_portad[['folio', 'rel']], on='folio', how='inner')
    filtered = merged[merged['crh02_1'] == 1]
    grouped = (
        filtered
        .groupby('rel')
        .agg(
            total_value=('crh02_2', lambda x: x.fillna(0).sum()),
            household_count=('folio', 'nunique')
        )
        .reset_index()
    )
    result = (
        grouped
        .query('household_count >= 50 and total_value > 100000')
        .sort_values('total_value', ascending=False)
        .head(10)
        .reset_index(drop=True)
    )
    return result[['rel', 'total_value', 'household_count']]