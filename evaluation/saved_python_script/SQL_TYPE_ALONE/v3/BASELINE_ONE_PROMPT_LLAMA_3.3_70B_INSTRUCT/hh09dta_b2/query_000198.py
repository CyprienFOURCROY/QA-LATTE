import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    merged_df = pd.merge(df_portad, df_inr, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    filtered_df = merged_df[(merged_df['inr02a'] == 1.0) & (merged_df['crh02_1'] == 1.0)]

    state_counts = filtered_df['ent'].value_counts().head(5)
    state_ages = filtered_df.groupby('ent')['edad'].mean()

    result_df = pd.DataFrame({
        'State': state_counts.index,
        'Count': state_counts.values,
        'Average Age': state_ages[state_counts.index].values
    })

    return result_df