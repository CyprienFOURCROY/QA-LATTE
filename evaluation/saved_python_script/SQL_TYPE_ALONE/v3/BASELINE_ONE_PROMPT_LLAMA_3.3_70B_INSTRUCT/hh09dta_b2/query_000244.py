import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_inr, on='folio', how='inner')

    # Replace missing values in 'inr03c' with 0
    merged_df['inr03c'] = merged_df['inr03c'].fillna(0)

    # Group by 'ent' and calculate the average of 'inr03c'
    avg_inr03c = merged_df.groupby('ent')['inr03c'].mean().reset_index()

    return avg_inr03c