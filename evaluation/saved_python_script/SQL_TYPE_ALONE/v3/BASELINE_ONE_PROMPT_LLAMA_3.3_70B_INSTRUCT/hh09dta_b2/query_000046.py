import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    merged_df = pd.merge(df_portad, df_crh, on='folio')
    merged_df = pd.merge(merged_df, df_vlh, on='folio')

    filtered_df = merged_df[(merged_df['vlh04'] == 3) | (merged_df['vlh04'] == 4)]
    filtered_df = filtered_df[filtered_df['crh02_1'] == 1]

    grouped_df = filtered_df.groupby('ent')['edad'].mean().reset_index()
    top_10_states = grouped_df.nlargest(10, 'edad')

    return top_10_states