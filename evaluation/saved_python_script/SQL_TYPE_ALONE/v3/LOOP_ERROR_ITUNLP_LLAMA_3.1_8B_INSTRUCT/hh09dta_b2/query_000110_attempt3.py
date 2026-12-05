import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_in[df_in["crh02_1"] == 1]

    # Merge with ii_portad to get "State" and "Age Interviewed"
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Group by "State" and calculate average "Last 12 months money value in pesos owed credit/loans" and "Age Interviewed"
    df_grouped = df_merged.groupby("ent", observed=True)[["crh02_2", "edad"]].mean().reset_index()

    # Filter out missing values
    df_grouped = df_grouped.dropna(subset=["crh02_2"])

    # Sort by average "Last 12 months money value in pesos owed credit/loans" in descending order
    df_sorted = df_grouped.sort_values(by="crh02_2", ascending=False)

    # Select top 5 rows
    df_top5 = df_sorted.head(5)

    # Calculate average "Age Interviewed" for each "State"
    df_top5["avg_age"] = df_top5["edad"]

    # Calculate average "Last 12 months money value in pesos owed credit/loans" for each "State"
    df_top5["avg_crh02_2"] = df_top5["crh02_2"]

    return df_top5