import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    merged_df = pd.merge(df_portad, df_crh, on='folio')
    merged_df = pd.merge(merged_df, df_se, on='folio')

    filtered_df = merged_df[(merged_df['crh02_1'] == 1) & (merged_df['se01b'] == 1)]

    avg_age = filtered_df['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})