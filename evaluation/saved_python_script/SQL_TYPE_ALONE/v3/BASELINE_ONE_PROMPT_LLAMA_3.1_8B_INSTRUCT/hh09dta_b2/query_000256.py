import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households for which the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    df_crh_filtered = df_crh[df_crh["vlh08a"] == 1]

    # Group by "State" and count the number of households for each state
    df_crh_grouped = df_crh_filtered.groupby("ent").size().reset_index(name="count")

    # Filter states for which the average "Age Interviewed" of these households is greater than 40
    df_crh_grouped_filtered = df_crh_grouped[df_crh_grouped["count"] > 0]

    # Group by "State" and calculate the average "Age Interviewed" for each state
    df_crh_grouped_filtered = df_crh_grouped_filtered.merge(df_portad[["ent", "edad"]], on="ent", suffixes=("", "_avg"))

    # Calculate the average "Age Interviewed" for each state
    df_crh_grouped_filtered = df_crh_grouped_filtered.groupby("ent")["edad_avg"].mean().reset_index()

    # Sort the states by the average "Age Interviewed" in descending order
    df_crh_grouped_filtered = df_crh_grouped_filtered.sort_values("edad_avg", ascending=False)

    # Return the top 5 states with the highest number of households
    return df_crh_grouped_filtered.head(5)[["ent", "edad_avg", "count"]]