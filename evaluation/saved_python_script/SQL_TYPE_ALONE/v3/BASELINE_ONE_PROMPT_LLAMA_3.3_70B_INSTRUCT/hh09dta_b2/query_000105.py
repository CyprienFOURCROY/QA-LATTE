import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_nna, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[
        (merged_df['nna01'] == 1.0) & 
        (merged_df['crh04_1'] == 1.0) & 
        (merged_df['crh04_2'] > 0) & 
        (merged_df['edad'] >= 30)
    ]

    grouped_df = filtered_df.groupby('ent')['crh04_2'].agg(['mean', 'count']).reset_index()
    grouped_df = grouped_df.sort_values(by='mean', ascending=False).head(10)

    return grouped_df[['ent', 'mean', 'count']].rename(columns={'ent': 'State', 'mean': 'Average Value', 'count': 'Number of Households'})