import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_se, on='folio')

    filtered_df = merged_df[(merged_df['vlh04'] >= 3) & (merged_df['se01a'] == 1)]

    avg_age = filtered_df['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})