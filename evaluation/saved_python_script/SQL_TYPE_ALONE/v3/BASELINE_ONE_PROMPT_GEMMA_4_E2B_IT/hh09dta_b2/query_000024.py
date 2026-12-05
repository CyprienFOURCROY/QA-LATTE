import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah_enriched = tables["ii_ah_enriched"]

    # Merge the tables on 'folio'
    df_merged = pd.merge(df_portad, df_ah_enriched, on='folio', how='inner')

    # Calculate the average of 'vlh18a' (Total times entered rob house/business/parcel since 2005), ignoring missing values
    # We use .mean() which automatically handles NaN values by ignoring them.
    average_rob_count_by_state = df_merged.groupby('ent')['vlh18a'].mean().reset_index()
    average_rob_count_by_state.rename(columns={'vlh18a': 'average_rob_count'}, inplace=True)

    # Sort by the average count in descending order and select the top 5
    top_5_states = average_rob_count_by_state.sort_values(by='average_rob_count', ascending=False).head(5)

    return top_5_states