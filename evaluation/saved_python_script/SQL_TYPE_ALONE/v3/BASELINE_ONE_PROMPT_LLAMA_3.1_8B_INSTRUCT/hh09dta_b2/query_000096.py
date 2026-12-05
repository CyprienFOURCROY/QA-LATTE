import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_in[df_in["vlh04"] == 3]

    # Merge with ii_portad to get "Age Interviewed"
    unsafe_households = pd.merge(unsafe_households, df_portad, on="folio")

    # Group by "State" and calculate average "Age Interviewed"
    state_avg_age = unsafe_households.groupby("ent")["edad"].mean().reset_index()

    # Filter states with at least 20 households
    state_avg_age = state_avg_age[state_avg_age["edad"].count() >= 20]

    # Sort by average "Age Interviewed" in descending order
    state_avg_age = state_avg_age.sort_values(by="edad", ascending=False)

    # Select top 5 states
    top_states = state_avg_age.head(5)

    # Calculate the number of households for each state
    top_states["count"] = top_states["edad"].count()

    return top_states