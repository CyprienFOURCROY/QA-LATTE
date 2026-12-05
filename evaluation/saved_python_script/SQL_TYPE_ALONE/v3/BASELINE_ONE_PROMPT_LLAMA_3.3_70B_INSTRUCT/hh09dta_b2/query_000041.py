import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_ah, on='folio')
    merged_df = pd.merge(merged_df, df_crh, on='folio')

    # Filter the data
    filtered_df = merged_df[(merged_df['ah03d'] == 1) & (merged_df['crh02_1'] == 1)]

    # Group by 'ent' and calculate the average 'edad'
    avg_edad = filtered_df.groupby('ent')['edad'].mean().reset_index()

    # Filter the average 'edad' to be greater than 30
    result_df = avg_edad[avg_edad['edad'] > 30]

    return result_df