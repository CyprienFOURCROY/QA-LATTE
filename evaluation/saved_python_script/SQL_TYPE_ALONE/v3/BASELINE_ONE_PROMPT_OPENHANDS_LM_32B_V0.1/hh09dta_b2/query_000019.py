import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns electronic device
    households_with_electronic = df_ah[df_ah["ah03e"] == 1.0]

    # Merge with portad to get state information
    merged_df = pd.merge(households_with_electronic, df_portad, on="folio")

    # Calculate average value of electronic devices per state
    merged_df["ah04e_2"] = merged_df["ah04e_2"].fillna(0)  # Fill missing values with 0
    avg_values_by_state = merged_df.groupby("ent")["ah04e_2"].mean().reset_index()

    # Sort by average value in descending order and get top 10 states
    top_10_states = avg_values_by_state.sort_values(by="ah04e_2", ascending=False).head(10)

    return top_10_states