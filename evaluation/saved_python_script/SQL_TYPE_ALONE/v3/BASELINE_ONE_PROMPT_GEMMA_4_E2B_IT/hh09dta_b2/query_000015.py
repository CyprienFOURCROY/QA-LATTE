import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna_enriched = tables["ii_nna_enriched"]

    # Merge the two tables on 'folio'
    merged_df = pd.merge(df_portad, df_nna_enriched, on='folio', how='inner')

    # Filter for households where "HHM owns/shares non-ag business" (nna01) is "Yes" (1)
    filtered_df = merged_df[merged_df['nna01'] == 1]

    # Calculate the average "Age Interviewed" (edad)
    average_age = filtered_df['edad'].mean()

    return pd.DataFrame({"average_age": [average_age]})