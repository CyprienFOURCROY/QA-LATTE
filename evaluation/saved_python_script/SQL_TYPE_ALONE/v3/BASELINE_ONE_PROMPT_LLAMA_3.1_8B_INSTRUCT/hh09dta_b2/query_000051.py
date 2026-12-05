import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Result Interview" is 20 and whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_filtered = df_in[(df_in["inr02a"] == 1) & (df_portad["rel"] == 20)]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_filtered = df_filtered.merge(df_ah, on="folio", suffixes=("", "_ah"))
    df_filtered = df_filtered[(df_filtered["ah03a"] == 1) & (~df_filtered["ah03a_ah"].isnull())]

    # Group by "State" and calculate the average "Age Interviewed" and count of households
    df_grouped = df_filtered.groupby("ent")["edad"].mean().reset_index()
    df_grouped = df_grouped.rename(columns={"edad": "average_age"})
    df_grouped["count"] = df_filtered.groupby("ent").size()

    # Filter households with at least 5 households
    df_grouped = df_grouped[df_grouped["count"] >= 5]

    # Sort by average "Age Interviewed" in descending order and select the top 5
    df_grouped = df_grouped.sort_values("average_age", ascending=False).head(5)

    return df_grouped