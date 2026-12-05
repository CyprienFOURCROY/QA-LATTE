import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Households that own poultry, reported value, and have non-missing value
    ah_cond = (df_ah["ah03m"] == 1.0) & (df_ah["ah04m_1"] == 1.0) & (df_ah["ah04m_2"].notna())
    ah_sel = df_ah.loc[ah_cond, ["folio", "ah04m_2"]].copy()

    # Aggregate to household level (average in case of duplicates)
    val_by_folio = ah_sel.groupby("folio", as_index=False, dropna=False)["ah04m_2"].mean()

    # Compute threshold: average value among those with Liconsa Milk == Yes
    in_sel = df_in[["folio", "in03a"]].copy()
    val_with_in = val_by_folio.merge(in_sel, on="folio", how="left")
    threshold_vals = val_with_in.loc[val_with_in["in03a"] == 1.0, "ah04m_2"]
    threshold_mean = threshold_vals.mean()

    # Filter households with value > threshold
    if np.isnan(threshold_mean):
        high_val = val_by_folio.iloc[0:0].copy()
    else:
        high_val = val_by_folio.loc[val_by_folio["ah04m_2"] > threshold_mean].copy()

    # Map to State (ent) at household level
    ent_by_folio = df_portad[["folio", "ent"]].drop_duplicates(subset=["folio"], keep="first")
    high_val = high_val.merge(ent_by_folio, on="folio", how="left")

    # Group by State and compute metrics
    result = (
        high_val.dropna(subset=["ent"])
        .groupby("ent", as_index=False)
        .agg(avg_value_poultry=("ah04m_2", "mean"), num_households=("folio", "nunique"))
        .sort_values(by="avg_value_poultry", ascending=False)
        .head(10)
    )

    return result