import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge tables on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where HHM owns bicycles (ah03c == 1)
    filtered_df = merged_df[merged_df['ah03c'] == 1.0]

    # Select required columns and sort by 'edad' descending
    result_df = filtered_df[['folio', 'edad']].sort_values(by='edad', ascending=False)

    return result_df