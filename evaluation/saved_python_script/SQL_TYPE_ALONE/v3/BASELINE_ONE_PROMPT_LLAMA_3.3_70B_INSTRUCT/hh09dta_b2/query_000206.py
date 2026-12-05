import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where "HHM owns motor car?" is "Yes"
    df_ah_filtered = df_ah[df_ah['ah03d1'] == 1.0]

    # Filter households where "Last 12 months received Pronjag?" is "Yes"
    df_in_filtered = df_in[df_in['in03b'] == 1.0]

    # Get unique "State" values from df_in_filtered
    states = df_in_filtered.merge(df_portad, on='folio')['ent'].unique()

    # Filter df_ah_filtered to only include households with "State" in states
    df_ah_filtered = df_ah_filtered.merge(df_portad, on='folio')[df_portad['ent'].isin(states)]

    # Group by "State" and calculate average "Age Interviewed"
    avg_age = df_ah_filtered.groupby('ent')['edad'].mean().reset_index()

    # Sort by average "Age Interviewed" in descending order and get top 3
    top_3 = avg_age.sort_values(by='edad', ascending=False).head(3)

    return top_3