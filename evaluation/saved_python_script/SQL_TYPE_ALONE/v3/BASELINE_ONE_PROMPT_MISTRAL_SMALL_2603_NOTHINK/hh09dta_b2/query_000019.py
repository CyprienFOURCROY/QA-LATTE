import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge tables on folio and ls
    df_merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where HHM owns electronic device (ah03e == 1)
    df_filtered = df_merged[df_merged['ah03e'] == 1.0]

    # Replace missing values in ah04e_2 with 0
    df_filtered['ah04e_2'] = df_filtered['ah04e_2'].fillna(0)

    # Group by state (ent) and calculate average value of electronic device
    result = df_filtered.groupby('ent')['ah04e_2'].mean().reset_index()

    # Sort by average value descending and take top 10
    result = result.sort_values('ah04e_2', ascending=False).head(10)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Value_Electronic_Device']

    return result