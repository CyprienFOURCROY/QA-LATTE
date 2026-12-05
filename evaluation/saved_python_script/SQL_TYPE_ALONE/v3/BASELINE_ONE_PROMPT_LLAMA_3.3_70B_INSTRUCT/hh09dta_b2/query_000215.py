import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_inr, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[
        (merged_df['edad'] > 30) &
        (merged_df['crh01_1b'] == 2.0) &
        (merged_df['inr02a'] == 1.0)
    ]

    sorted_df = filtered_df.sort_values(by='edad', ascending=False).head(10)

    return sorted_df