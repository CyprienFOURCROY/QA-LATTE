import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]

    # 1. Filter households where "Age Interviewed" (edad) is greater than 0
    df_filtered = df_portad[df_portad['edad'] > 0].copy()

    # 2. Calculate the maximum "Age Interviewed" (edad) for each "State" (ent)
    max_ages_by_state = df_filtered.groupby('ent')['edad'].max()

    # 3. Find the 5 states with the highest maximum age
    top_5_states = max_ages_by_state.sort_values(ascending=False).head(5)

    # 4. Format the result
    result_df = pd.DataFrame({
        'State': top_5_states.index.astype(str),
        'Max Age Interviewed': top_5_states.values
    })

    return result_df