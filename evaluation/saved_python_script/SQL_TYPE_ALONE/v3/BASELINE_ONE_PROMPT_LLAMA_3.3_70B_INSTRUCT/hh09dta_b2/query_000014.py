import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    filtered_df = merged_df[merged_df['vlh13'] > 0]

    state_avg_age = filtered_df.groupby('ent')['edad'].mean().reset_index()
    top_5_states = state_avg_age.nlargest(5, 'edad')

    return top_5_states