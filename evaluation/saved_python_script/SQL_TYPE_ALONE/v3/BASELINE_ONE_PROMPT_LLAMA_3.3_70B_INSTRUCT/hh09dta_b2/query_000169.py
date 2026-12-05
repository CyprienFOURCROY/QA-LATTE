import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    merged_df = pd.merge(df_portad, df_nna, on='folio')

    filtered_df = merged_df[(merged_df['nna01'] == 1) & (merged_df['edad'] >= 18)]

    average_age_by_state = filtered_df.groupby('ent')['edad'].mean().reset_index()

    return average_age_by_state