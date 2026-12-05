import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    df_filtered = df_ah[df_ah['ah03c'] == 1]
    df_merged = df_filtered.merge(df_portad[['folio', 'edad']], on='folio', how='inner')
    df_unique = df_merged.drop_duplicates(subset='folio', keep='first')
    df_sorted = df_unique[['folio', 'edad']].sort_values('edad', ascending=False)
    return df_sorted