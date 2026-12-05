import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[
        (merged_df['crh02_1'] == 1) & 
        (merged_df['in01b_1'] == 1) & 
        (merged_df['crh02_2'] > 0)
    ]

    grouped_df = filtered_df.groupby('ent')[['edad', 'crh02_2']].agg({
        'edad': 'mean',
        'crh02_2': 'sum'
    })

    filtered_grouped_df = grouped_df[grouped_df['edad'] > 40]

    sorted_df = filtered_grouped_df.sort_values(by='crh02_2', ascending=False).head(5)

    result_df = pd.DataFrame({
        'State': sorted_df.index,
        'Total Last 12 months money value in pesos owed credit/loans': sorted_df['crh02_2'],
        'Average Age Interviewed': sorted_df['edad']
    })

    return result_df