import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households where "District persons using drugs in streets?" is "Yes" and "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_portad.merge(df_vlh, on="folio")
    filtered_df = filtered_df.merge(df_nna, on="folio")
    filtered_df = filtered_df[(filtered_df["vlh01c"] == 1) & (filtered_df["nna01"] == 1)]

    # Group by "State" and calculate average "Age Interviewed"
    avg_age_by_state = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Calculate overall average "Age Interviewed"
    overall_avg_age = filtered_df["edad"].mean()

    # Filter households where average "Age Interviewed" is greater than overall average "Age Interviewed"
    filtered_avg_age_by_state = avg_age_by_state[avg_age_by_state["edad"] > overall_avg_age]

    # Sort households by average "Age Interviewed" in descending order
    filtered_avg_age_by_state = filtered_avg_age_by_state.sort_values(by="edad", ascending=False)

    return filtered_avg_age_by_state