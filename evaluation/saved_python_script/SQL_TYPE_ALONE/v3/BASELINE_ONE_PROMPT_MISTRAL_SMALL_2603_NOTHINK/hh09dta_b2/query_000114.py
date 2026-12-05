import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where "Amount received directly Other Government Program" > 0
    # Column in ii_in: in02a10
    filtered = df_in[df_in['in02a10'] > 0]

    # Merge with ii_portad to get state information
    merged = pd.merge(filtered, df_portad, on='folio', how='inner')

    # Group by state (ent) and calculate average of in02a10
    grouped = merged.groupby('ent')['in02a10'].mean().reset_index()

    # Sort by average in descending order and take top 5
    top5 = grouped.sort_values('in02a10', ascending=False).head(5)

    return top5