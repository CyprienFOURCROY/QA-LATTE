import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    # and "Age Interviewed" is at least 18
    filtered = df_portad.merge(df_crh, on="folio", how="inner")
    filtered = filtered[(filtered["crh02_1"] == 1.0) & (filtered["edad"] >= 18)]

    # Group by state (ent) and calculate average age and count
    result = filtered.groupby("ent").agg(
        average_age=("edad", "mean"),
        count=("ent", "size")
    ).reset_index()

    # Filter states where average age > 35
    result = result[result["average_age"] > 35]

    # Sort by average_age descending and take top 5
    result = result.sort_values("average_age", ascending=False).head(5)

    return result[["ent", "average_age", "count"]]