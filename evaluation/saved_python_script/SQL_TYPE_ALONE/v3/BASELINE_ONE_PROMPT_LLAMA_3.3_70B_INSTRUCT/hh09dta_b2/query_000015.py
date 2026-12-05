import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    merged_df = pd.merge(df_portad, df_nna, on='folio', how='inner')
    filtered_df = merged_df[merged_df['nna01'] == 1.0]
    avg_age = filtered_df['edad'].mean()

    return pd.DataFrame(
        {"average_age": [avg_age]}
    )