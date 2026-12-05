import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" (vlh04) is "Very safe" (value 1)
    df_vlh_safe = df_vlh[df_vlh['vlh04'] == 1]

    # Merge ii_portad and filtered ii_vlh on 'folio'
    df_merged = pd.merge(df_portad, df_vlh_safe, on='folio', how='inner')

    # Calculate the average 'edad' grouped by 'ent' (State)
    average_age = df_merged.groupby('ent')['edad'].mean()

    return pd.DataFrame({"average_age": [average_age]})