import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Individual ID" is "01" and for which the answer to "HHM owns living house?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_portad.merge(df_crh, on="folio")
    filtered_df = filtered_df.merge(df_se, on="folio")
    filtered_df = filtered_df.merge(df_ah, on="folio")
    filtered_df = filtered_df[(filtered_df["ls"] == "01") & (filtered_df["ah03a"] == 1) & (filtered_df["crh02_1"] == 1)]

    # Group by "State" and calculate average "Age Interviewed" and count of households
    grouped_df = filtered_df.groupby("ent")["edad"].agg(["mean", "count"]).reset_index()

    # Sort by average "Age Interviewed" in descending order and select top 5
    sorted_df = grouped_df.sort_values(by="mean", ascending=False).head(5)

    return sorted_df