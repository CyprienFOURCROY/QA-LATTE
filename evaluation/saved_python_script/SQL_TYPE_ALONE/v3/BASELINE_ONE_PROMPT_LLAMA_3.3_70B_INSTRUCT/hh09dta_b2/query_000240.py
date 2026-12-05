import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on='folio')

    filtered_df = merged_df[(merged_df['vlh04'] == 3) | (merged_df['vlh04'] == 4)]
    filtered_df = filtered_df[filtered_df['ah03e'] == 1]

    grouped_df = filtered_df.groupby('ent')['vlh13'].mean().reset_index()
    top_3_states = grouped_df.nlargest(3, 'vlh13')

    return top_3_states