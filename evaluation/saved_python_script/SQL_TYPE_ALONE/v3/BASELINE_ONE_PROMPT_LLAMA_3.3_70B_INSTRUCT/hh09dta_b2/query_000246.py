import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    df_se_filtered = df_se[df_se["se01c"] == 1.0]

    # Filter households whose "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    df_crh_filtered = df_crh[df_crh["crh01_1a"] == 1.0]

    # Merge the filtered dataframes on "folio"
    df_merged = pd.merge(df_se_filtered[["folio"]], df_crh_filtered[["folio"]], on="folio")

    # Merge the merged dataframe with "ii_portad" on "folio"
    df_merged = pd.merge(df_merged, df_portad[["folio", "ent", "edad"]], on="folio")

    # Group by "State" and calculate the average "Age Interviewed" and count of households
    df_grouped = df_merged.groupby("ent").agg({"edad": ["mean", "count"]})

    # Rename the columns
    df_grouped.columns = ["average_age", "count"]

    # Filter the groups with at least 50 households
    df_filtered = df_grouped[df_grouped["count"] >= 50]

    # Sort the groups by average age in descending order and select the top 5
    df_sorted = df_filtered.sort_values("average_age", ascending=False).head(5)

    # Reset the index
    df_sorted = df_sorted.reset_index()

    return df_sorted[["ent", "average_age", "count"]]