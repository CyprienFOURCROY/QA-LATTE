import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households with Age Interviewed greater than 0
    filtered_df = df_portad[df_portad["edad"] > 0]

    # Merge the filtered households with the ii_inr table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Group by State and find the maximum Age Interviewed for each State
    max_age_by_state = merged_df.groupby("ent")["edad"].max().reset_index()

    # Sort the maximum Age Interviewed in descending order and select the top 5
    top_5_max_age = max_age_by_state.sort_values("edad", ascending=False).head(5)

    # Return the top 5 States with their maximum Age Interviewed
    return top_5_max_age