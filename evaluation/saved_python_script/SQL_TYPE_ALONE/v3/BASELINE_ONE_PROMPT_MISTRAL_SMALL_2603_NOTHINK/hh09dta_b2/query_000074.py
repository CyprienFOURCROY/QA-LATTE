import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households with age > 0
    filtered_portad = df_portad[df_portad['edad'] > 0]

    # Group by state and find max age for each state
    state_max_age = filtered_portad.groupby('ent')['edad'].max().reset_index()

    # Sort by max age descending and get top 5 states
    top_5_states = state_max_age.sort_values('edad', ascending=False).head(5)

    # Rename columns for clarity
    result = top_5_states.rename(columns={'ent': 'State', 'edad': 'Max_Age'})

    return result