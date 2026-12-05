import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    # Filter households that own/shares non-ag business
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    # Merge with state information
    df_merged = df_nna_yes.merge(df_portad[["folio", "ent"]], on="folio", how="inner")
    # Keep unique households
    df_unique = df_merged.drop_duplicates(subset="folio")
    # Group by state
    grp = df_unique.groupby("ent")
    result = grp.agg(
        average_nna02=("nna02", lambda x: x.mean(skipna=True)),
        count=("folio", "size")
    ).reset_index()
    # Filter states with average >= 0
    result = result[result["average_nna02"] >= 0]
    # Sort by average descending and take top 5
    result = result.sort_values("average_nna02", ascending=False).head(5)
    return result.rename(columns={"ent": "State", "average_nna02": "Average", "count": "Count"})