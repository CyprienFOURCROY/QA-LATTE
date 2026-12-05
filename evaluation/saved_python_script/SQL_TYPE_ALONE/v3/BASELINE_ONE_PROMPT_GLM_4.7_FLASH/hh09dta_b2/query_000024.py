import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Merge the tables on the household ID (folio) to link state information with the robbery data
    merged = pd.merge(df_vlh, df_portad, on='folio', how='inner')

    # Select the relevant columns: State (ent) and Total times entered rob house/business/parcel since 2005 (vlh18a)
    df = merged[['ent', 'vlh18a']]

    # Filter out rows where the target column (vlh18a) is missing
    df = df.dropna(subset=['vlh18a'])

    # Group by State (ent) and calculate the mean of the target column
    avg_by_state = df.groupby('ent')['vlh18a'].mean().reset_index()

    # Sort the results by the average in descending order and select the top 5
    top_5 = avg_by_state.sort_values(by='vlh18a', ascending=False).head(5)

    return top_5