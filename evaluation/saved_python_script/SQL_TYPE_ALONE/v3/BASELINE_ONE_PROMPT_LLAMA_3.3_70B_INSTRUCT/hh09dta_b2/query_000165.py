import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_se, on='folio')

    filtered_df = merged_df[(merged_df['in03c_1'] == 1) & (merged_df['se01c'] == 1)]

    state_avg_age = filtered_df.groupby('ent')['edad'].mean().reset_index()
    top_10_states = state_avg_age.nlargest(10, 'edad')

    return top_10_states