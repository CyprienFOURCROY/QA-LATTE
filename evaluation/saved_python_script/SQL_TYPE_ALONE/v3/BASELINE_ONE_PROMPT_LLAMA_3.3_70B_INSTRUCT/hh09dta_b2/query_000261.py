import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[
        (merged_df['crh02_1'] == 1) & 
        (merged_df['vlh04'].isin([3, 4])) & 
        (merged_df['edad'].mean() > 45)
    ]

    grouped_df = filtered_df.groupby('ent')['edad'].agg(['mean', 'count']).reset_index()
    sorted_df = grouped_df.sort_values(by='mean', ascending=False).head(5)

    result_df = sorted_df[['ent', 'mean', 'count']]

    return result_df