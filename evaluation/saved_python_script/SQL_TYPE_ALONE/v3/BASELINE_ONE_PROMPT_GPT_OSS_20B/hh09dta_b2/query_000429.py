import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]
    df_yes = df_vlh[df_vlh["vlh08a"] == 1].copy()
    df_merged = df_yes.merge(df_portad[['folio', 'ent']], on='folio', how='left')
    household_counts = df_merged.groupby('ent')['folio'].nunique()
    record_counts = df_merged.groupby('ent').apply(lambda g: g['vlh04'].notna().sum())
    result = pd.DataFrame({
        'State': household_counts.index,
        'HouseholdCount': household_counts.values,
        'RecordCount': record_counts.values
    })
    result = result.sort_values('HouseholdCount', ascending=False).head(5).reset_index(drop=True)
    return result