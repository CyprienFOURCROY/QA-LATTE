import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    merged_df = pd.merge(df_portad, df_in, on='folio')
    merged_df = pd.merge(merged_df, df_ah, on='folio')

    filtered_df = merged_df[
        (merged_df['in02a10'] > 0) &
        (merged_df['ah03d'] == 1) &
        (merged_df['edad'] > 18)
    ]

    return filtered_df