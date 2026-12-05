import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge tables on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where HHM owns electronic device (ah03e == 1.0)
    filtered = merged[merged['ah03e'] == 1.0]

    # Group by state (ent) and calculate average age
    result = filtered.groupby('ent')['edad'].mean().reset_index()

    # Rename columns for clarity
    result.columns = ['State', 'Average_Age_Interviewed']

    return result