import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Filter households with Result Interview = 20
    filtered_portad = df_portad[df_portad['rel'] == 20.0]

    # Merge with ii_inr to get state information (ent) for these households
    merged = pd.merge(filtered_portad, df_inr, on='folio', how='inner')

    # Group by state (ent) and calculate average age
    result = merged.groupby('ent')['edad'].mean().reset_index()

    # Sort by average age descending
    result = result.sort_values('edad', ascending=False)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Age_Interviewed']

    return result