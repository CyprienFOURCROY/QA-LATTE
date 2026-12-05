import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge portad with ah on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Calculate total value electronic device per household (missing as 0)
    merged['total_electronic'] = merged['ah04e_2'].fillna(0)

    # Group by state and calculate average total electronic device value
    result = merged.groupby('ent')['total_electronic'].mean().reset_index()

    # Sort by average descending
    result = result.sort_values('total_electronic', ascending=False)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Total_Value_Electronic_Device']

    return result