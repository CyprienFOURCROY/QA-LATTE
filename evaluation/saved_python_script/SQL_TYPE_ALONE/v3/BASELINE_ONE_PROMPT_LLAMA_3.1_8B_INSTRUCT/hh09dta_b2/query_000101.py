import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]

    # Merge the filtered households with the ii_portad and ii_in tables
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    df_merged = pd.merge(df_merged, df_in, on="folio")

    # Group by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans"
    # ignoring missing values
    df_grouped = df_merged.groupby("ent")["crh02_2"].mean().reset_index()

    # Filter the groups where the average is at least 2000
    df_filtered = df_grouped[df_grouped["crh02_2"] >= 2000]

    # Sort the groups by the average in descending order
    df_sorted = df_filtered.sort_values("crh02_2", ascending=False)

    # Select the top 5 groups
    df_top5 = df_sorted.head(5)

    # Group by "State" and calculate the number of households
    df_grouped = df_merged.groupby("ent").size().reset_index(name="count")

    # Merge the top 5 groups with the count of households
    df_merged = pd.merge(df_top5, df_grouped, on="ent")

    # Return the result
    return df_merged