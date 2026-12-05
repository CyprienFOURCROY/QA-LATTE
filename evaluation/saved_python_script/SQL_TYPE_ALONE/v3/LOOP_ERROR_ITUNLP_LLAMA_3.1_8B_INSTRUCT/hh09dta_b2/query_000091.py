import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_in[df_in["in02a10"] == 1]

    # Merge with ii_portad and ii_ah tables
    merged_df = pd.merge(filtered_df, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_ah, on="folio")

    # Filter households for which the average "Value living house" of these households (ignoring missing values) is at least 50000
    filtered_df = merged_df[(merged_df["ah04a_1"] == 1) & (merged_df["ah04a_2"].notna()) & (merged_df["ah04a_2"].astype(float) >= 50000)]

    # Group by "State" and calculate average "Value living house" and count of households
    grouped_df = filtered_df.groupby("ent")["ah04a_2"].mean().reset_index()
    grouped_df = pd.merge(grouped_df, filtered_df.groupby("ent")["folio"].count().reset_index(), on="ent", suffixes=("", "_count"))

    # Sort by average "Value living house" in descending order and select top 5 values
    sorted_df = grouped_df.sort_values(by="ah04a_2", ascending=False).head(5)

    return sorted_df