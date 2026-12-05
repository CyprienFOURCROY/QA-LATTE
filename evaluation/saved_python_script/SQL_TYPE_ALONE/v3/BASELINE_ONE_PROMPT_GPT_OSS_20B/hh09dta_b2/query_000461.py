import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    # Filter households that produced/sold dairy food in last 12 months
    df_inr_filtered = df_inr[df_inr["inr02a"] == 1]
    # Keep unique households from portad
    df_portad_unique = df_portad.drop_duplicates(subset="folio")
    # Merge on household ID
    merged = df_inr_filtered.merge(
        df_portad_unique[["folio", "edad", "ent"]],
        on="folio",
        how="inner"
    )
    # Compute average age per state
    result = (
        merged.groupby("ent", as_index=False)["edad"]
        .mean()
        .rename(columns={"edad": "average_age"})
    )
    # Keep only states with average age > 40 and sort descending
    result = result[result["average_age"] > 40]
    result = result.sort_values("average_age", ascending=False).reset_index(drop=True)
    return result