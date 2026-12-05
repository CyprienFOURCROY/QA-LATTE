import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Entered force rob in HH" is "Yes, into the dwelling you currently live in" and whose "Borrowed helped HH events" is "Borrowed"
    filtered_df = df_vlh[(df_vlh["vlh12a"] == 1) & (df_vlh["se05_1a"] == 1)]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged households by "State" and calculate the average "Age Interviewed"
    avg_age_by_state = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Calculate the overall average "Age Interviewed"
    overall_avg_age = merged_df["edad"].mean()

    # Filter the average ages to include only those greater than the overall average
    filtered_avg_age_by_state = avg_age_by_state[avg_age_by_state["edad"] > overall_avg_age]

    return filtered_avg_age_by_state