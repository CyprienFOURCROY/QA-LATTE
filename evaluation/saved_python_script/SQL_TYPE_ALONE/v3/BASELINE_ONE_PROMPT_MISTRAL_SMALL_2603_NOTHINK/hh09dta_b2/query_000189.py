import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Merge portad with nna on folio to get household information
    df_merged = pd.merge(df_portad, df_nna, on='folio', how='left')

    # Group by state and calculate average age interviewed
    result = df_merged.groupby('ent')['edad'].mean().reset_index()

    # Sort by average age from lowest to highest
    result = result.sort_values('edad').reset_index(drop=True)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Age_Interviewed']

    return result