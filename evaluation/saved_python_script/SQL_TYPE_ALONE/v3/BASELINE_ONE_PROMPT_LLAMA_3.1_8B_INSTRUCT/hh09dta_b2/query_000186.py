import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value" and whose "Age Interviewed" is at least 18
    filtered_df = df_portad[df_portad["rel"] == 1].merge(df_crh, on="folio")
    filtered_df = filtered_df[(filtered_df["crh02_1"] == 1) & (filtered_df["edad"] >= 18)]

    # Group by "State" and calculate average "Age Interviewed"
    avg_age_by_state = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Filter states where average "Age Interviewed" is greater than 35
    avg_age_by_state = avg_age_by_state[avg_age_by_state["edad"] > 35]

    # Sort by average "Age Interviewed" in descending order and select top 5
    top_states = avg_age_by_state.sort_values("edad", ascending=False).head(5)

    # Calculate number of households for each state
    top_states["count"] = filtered_df.groupby("ent").size()

    return top_states