import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge on 'folio'
    df = pd.merge(df_portad, df_in, on="folio", how="inner")

    # Filter: Liconsa Milk == 1, Age >= 18
    mask = (df["in03a"] == 1.0) & (df["edad"] >= 18)
    df = df.loc[mask, ["ent", "in02a10"]]

    # Only consider non-missing in02a10 for averages
    df_nonmissing = df[~df["in02a10"].isna()]

    # Compute overall mean (ignoring missing)
    overall_mean = df_nonmissing["in02a10"].mean()

    # Group by 'ent': count households, mean in02a10 (ignoring missing)
    grouped = df.groupby("ent").agg(
        avg_in02a10 = ("in02a10", "mean"),
        n_households = ("in02a10", "count")
    ).reset_index()

    # Only keep states with avg_in02a10 >= overall_mean
    result = grouped[grouped["avg_in02a10"] >= overall_mean]

    # Sort descending by avg_in02a10
    result = result.sort_values("avg_in02a10", ascending=False)

    # Reset index for clean output
    result = result.reset_index(drop=True)

    return result