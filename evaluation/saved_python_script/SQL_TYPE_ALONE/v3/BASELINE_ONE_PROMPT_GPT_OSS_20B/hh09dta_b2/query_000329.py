import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    household_value = df_ah.groupby('folio')['ah04e_2'].sum().reset_index(name='total_electronic_value')
    df_hh = df_portad[['folio','ent']].drop_duplicates()
    df_merged = pd.merge(df_hh, household_value, on='folio', how='left')
    df_merged['total_electronic_value'] = df_merged['total_electronic_value'].fillna(0)
    result = df_merged.groupby('ent').agg(
        average_value=('total_electronic_value', 'mean'),
        household_count=('folio', 'nunique')
    ).reset_index()
    return result