import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households with unemployment/failure in last 5 years (Yes)
    df_se_filtered = df_se[df_se["se01c"] == 1]

    # Filter households with no savings
    df_crh_filtered = df_crh[df_crh["crh01_1a"] == 1]

    # Join on household ID
    df_merged = pd.merge(df_se_filtered, df_crh_filtered, on="folio", how="inner")

    # Keep only the respondent (rel == 1) to get age and state
    df_resp = df_portad[df_portad["rel"] == 1]
    df_final = pd.merge(df_merged, df_resp, on="folio", how="inner")

    # Group by state, compute average age and count of households
    result = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", "nunique"))
        .reset_index()
    )

    # Keep states with at least 50 households
    result = result[result["count"] >= 50]

    # Get top 5 states by average age
    result = result.sort_values("average_age", ascending=False).head(5)

    return result