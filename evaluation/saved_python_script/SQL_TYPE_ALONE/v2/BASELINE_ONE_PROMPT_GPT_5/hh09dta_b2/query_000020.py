import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households: produce/sell dairy food = Yes
    df_inr_yes = df_inr[df_inr["inr02a"] == 1][["folio"]].drop_duplicates()

    # Filter households: money owed credit/loans = Value
    df_crh_val = df_crh[df_crh["crh02_1"] == 1][["folio", "crh04_2"]].drop_duplicates()

    # Intersection of conditions
    hh = df_inr_yes.merge(df_crh_val, on="folio", how="inner")

    # Overall average of crh04_2 among these households (ignoring NaN)
    overall_avg = hh["crh04_2"].mean()

    # Map households to State (ent)
    df_state = df_portad[["folio", "ent"]].dropna(subset=["ent"]).drop_duplicates(subset=["folio"]).copy()
    try:
        df_state["ent"] = df_state["ent"].astype("Int64")
    except Exception:
        pass  # keep as is if conversion fails

    hh_state = hh.merge(df_state, on="folio", how="left").dropna(subset=["ent"])

    # Group by State and compute average crh04_2 (ignoring NaN)
    state_avg = hh_state.groupby("ent", as_index=False)["crh04_2"].mean().rename(columns={"crh04_2": "avg_crh04_2"})

    # Keep states with avg > overall average
    state_above = state_avg[state_avg["avg_crh04_2"] > overall_avg]

    # Top 5 states by highest average
    result = state_above.sort_values(by="avg_crh04_2", ascending=False).head(5).reset_index(drop=True)

    return result