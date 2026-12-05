import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    merged_df = pd.merge(df_portad, df_se, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[(merged_df['se01d'] == 1) & (merged_df['crh02_1'] == 1)]

    grouped_df = filtered_df.groupby(['se01d', 'crh02_1']).agg({
        'edad': 'mean',
        'folio': 'count'
    }).reset_index()

    result_df = pd.DataFrame({
        'average_age': [grouped_df['edad'].mean()],
        'number_of_households': [grouped_df['folio'].sum()]
    })

    return result_df