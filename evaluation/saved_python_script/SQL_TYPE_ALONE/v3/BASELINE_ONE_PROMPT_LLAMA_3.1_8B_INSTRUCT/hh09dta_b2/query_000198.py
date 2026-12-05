import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_in[(df_in["inr02a"] == 1) & (df_crh["crh02_1"] == 1)]

    # Merge the filtered dataframe with the portad dataframe
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and count the number of households
    grouped_df = merged_df.groupby("ent").size().reset_index(name="count")

    # Sort the grouped dataframe by count in descending order and select the top 5
    top_5_df = grouped_df.nlargest(5, "count")

    # Group by "State" and calculate the average "Age Interviewed"
    avg_age_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Merge the top 5 dataframe with the average age dataframe
    result_df = pd.merge(top_5_df, avg_age_df, on="ent")

    return result_df