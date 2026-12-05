import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter ii_ah for households where "Value electronic device?" is Yes (1)
    # Select folio and the value column
    filtered_ah = df_ah[df_ah['ah04e_1'] == 1][['folio', 'ah04e_2']]

    # Merge with ii_portad to get the State (ent)
    merged = pd.merge(filtered_ah, df_portad[['folio', 'ent']], on='folio')

    # Group by State (ent) and calculate the mean and count
    # mean() ignores NaN values by default
    result = merged.groupby('ent')['ah04e_2'].agg(['mean', 'count']).reset_index()

    # Rename columns
    result.columns = ['ent', 'average_value', 'count']

    # Sort by average_value in descending order and take the top 5
    result = result.sort_values(by='average_value', ascending=False).head(5)

    return result