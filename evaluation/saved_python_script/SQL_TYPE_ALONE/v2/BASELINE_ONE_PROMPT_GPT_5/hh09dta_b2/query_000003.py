import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"].copy()
    df_ah = tables["ii_ah"].copy()
    df_vlh = tables["ii_vlh"].copy()

    # Prepare portad with numeric ls for joining
    portad = df_portad[["folio", "ls", "ent", "edad"]].copy()
    portad["ls_join"] = pd.to_numeric(portad["ls"], errors="coerce")

    # Prepare ah with necessary columns
    ah = df_ah[["folio", "ls", "ah04e_1", "ah04e_2"]].copy()

    # Join ah with portad on folio and ls to get age and state of the interviewed individual
    merged = ah.merge(
        portad[["folio", "ls_join", "ent", "edad"]],
        left_on=["folio", "ls"],
        right_on=["folio", "ls_join"],
        how="inner"
    )

    # Merge with vlh to get robbery info since 2005
    vlh = df_vlh[["folio", "vlh18a"]].copy()
    merged = merged.merge(vlh, on="folio", how="inner")

    # Apply filters:
    # - Age Interviewed >= 18
    # - "Value electronic device?" == Yes (1)
    # - "Value electronic device" > 0
    # - "Total times entered rob house/business/parcel since 2005" == 0
    cond = (
        (merged["edad"] >= 18) &
        (merged["ah04e_1"] == 1) &
        (merged["ah04e_2"] > 0) &
        (merged["vlh18a"] == 0)
    )
    filt = merged.loc[cond, ["folio", "ent", "ah04e_2"]].dropna(subset=["ah04e_2", "ent"])

    if filt.empty:
        return pd.DataFrame(columns=["ent", "avg_value_electronic_device", "n_households"])

    # Ensure unique households (one record per folio)
    hh = filt.groupby("folio", as_index=False).agg(ent=("ent", "first"), ah04e_2=("ah04e_2", "first"))

    # Overall mean value of electronic device
    overall_mean = hh["ah04e_2"].mean()

    # Group by State and compute average and count
    by_state = hh.groupby("ent", as_index=False).agg(
        avg_value_electronic_device=("ah04e_2", "mean"),
        n_households=("folio", "nunique")
    )

    # Filter states with average > overall mean and get top 10 by average
    result = by_state[by_state["avg_value_electronic_device"] > overall_mean].sort_values(
        ["avg_value_electronic_device", "ent"], ascending=[False, True]
    ).head(10)

    return result.reset_index(drop=True)