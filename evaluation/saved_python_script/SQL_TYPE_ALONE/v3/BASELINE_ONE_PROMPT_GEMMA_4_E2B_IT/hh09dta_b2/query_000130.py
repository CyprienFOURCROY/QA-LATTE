import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the tables on 'folio'
    merged_df = pd.merge(df_portad, df_ah, on='folio', how='inner')

    # Filter for households where "HHM owns bicycles?" (ah03c) is "Yes" (1)
    filtered_df = merged_df[merged_df['ah03c'] == 1]

    # Sort by "Age Interviewed" (edad) from highest to lowest
    sorted_df = filtered_df.sort_values(by='edad', ascending=False)

    # Select the required columns: Household ID (folio) and Age Interviewed (edad)
    result_df = sorted_df[['folio', 'edad']]

    return result_df