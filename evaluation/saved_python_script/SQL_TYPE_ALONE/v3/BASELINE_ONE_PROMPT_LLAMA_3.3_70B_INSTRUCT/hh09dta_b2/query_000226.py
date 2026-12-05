import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_nna, on='folio')

    filtered_df = merged_df[(merged_df['in03a'] == 1) & (merged_df['nna01'] == 1)]

    state_avg_nna02 = filtered_df.groupby('ent')['nna02'].apply(lambda x: x.mean(skipna=True)).reset_index()
    state_avg_nna02 = state_avg_nna02[state_avg_nna02['nna02'] > 0.5]

    top_2_states = state_avg_nna02.nlargest(2, 'nna02')

    result = pd.DataFrame({
        'State': top_2_states['ent'],
        'Average': top_2_states['nna02'],
        'Count': [len(filtered_df[(filtered_df['ent'] == state) & (filtered_df['nna02'].notna())]) for state in top_2_states['ent']]
    })

    return result