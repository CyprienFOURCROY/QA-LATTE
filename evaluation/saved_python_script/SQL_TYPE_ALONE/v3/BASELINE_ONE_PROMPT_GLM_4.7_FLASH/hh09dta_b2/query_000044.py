import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the tables on folio to link state information with asset values
    merged = pd.merge(df_portad, df_ah, on='folio', how='inner')

    # Filter out rows where the value of living house is missing
    merged = merged.dropna(subset=['ah04a_2'])

    # Group by State (ent) and find the maximum value of living house
    max_values = merged.groupby('ent')['ah04a_2'].max()

    # Sort the values in descending order and select the top 5
    top_5 = max_values.sort_values(ascending=False).head(5)

    # Create the result DataFrame
    result = pd.DataFrame({
        'State': top_5.index,
        'Max Value living house': top_5.values
    })

    return result