import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Merge the three tables on 'folio'
    df_merged = pd.merge(df_portad, df_nna, on='folio')
    df_merged = pd.merge(df_merged, df_se, on='folio')

    # Group by 'ent' and calculate the average 'edad'
    df_grouped = df_merged.groupby('ent')['edad'].mean().reset_index()

    # Sort the result by 'ent' in ascending order
    df_sorted = df_grouped.sort_values(by='ent')

    return df_sorted