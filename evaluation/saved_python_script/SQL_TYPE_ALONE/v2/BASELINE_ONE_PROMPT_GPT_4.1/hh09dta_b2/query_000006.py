import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge to get age and amount received
    df = pd.merge(df_in, df_portad[["folio", "edad"]], on="folio", how="left")

    # Compute the average for the reference group:
    # - "Last 12 months received Liconsa Milk?" == "No" (in03a == 3)
    # - Age Interviewed >= 18
    # - Amount received directly Other Government Program > 0 (in02a10 > 0)
    mask_ref = (
        (df["in03a"] == 3.0) &
        (df["edad"] >= 18) &
        (df["in02a10"].notna()) &
        (df["in02a10"] > 0)
    )
    avg_amt = df.loc[mask_ref, "in02a10"].mean()

    # Now, select households:
    # - Amount received directly Other Government Program > 0
    # - Age Interviewed >= 18
    # - Amount received directly Other Government Program > avg_amt
    mask = (
        (df["in02a10"].notna()) &
        (df["in02a10"] > 0) &
        (df["edad"] >= 18) &
        (df["in02a10"] > avg_amt)
    )
    result = df.loc[mask, ["folio", "in02a10"]].copy()
    result = result.sort_values("in02a10", ascending=False).head(10)
    result = result.rename(columns={"folio": "Household ID", "in02a10": "Amount received directly Other Government Program"})
    result = result.reset_index(drop=True)
    return result