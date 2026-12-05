import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"][["folio", "vlh13a"]].copy()
    # Aggregate to one record per household
    vlh_agg = df_vlh.groupby("folio", as_index=False).agg({"vlh13a": "max"})
    # Filter households with at least 1 robbery since 2005
    robbed = vlh_agg[vlh_agg["vlh13a"].notna() & (vlh_agg["vlh13a"] >= 1)]
    if robbed.empty:
        return pd.DataFrame({"average_value_wash_machine_stove": [np.nan]})
    mean_robbed = robbed["vlh13a"].mean()
    robbed_gt_mean = robbed[robbed["vlh13a"] > mean_robbed]

    # Eggs production yes (1)
    df_inr = tables["ii_inr"][["folio", "inr02d"]].copy()
    inr_agg = df_inr.groupby("folio", as_index=False).agg({"inr02d": "min"})
    cond = robbed_gt_mean.merge(inr_agg, on="folio", how="left")
    cond = cond[cond["inr02d"] == 1.0]

    if cond.empty:
        return pd.DataFrame({"average_value_wash_machine_stove": [np.nan]})

    # Total value wash machine/stove per household (sum over members, NaN as 0)
    df_ah = tables["ii_ah"][["folio", "ah04f_2"]].copy()
    df_ah["ah04f_2"] = df_ah["ah04f_2"].fillna(0)
    ah_agg = df_ah.groupby("folio", as_index=False).agg(total_ah04f_2=("ah04f_2", "sum"))

    res = cond.merge(ah_agg, on="folio", how="left")
    res["total_ah04f_2"] = res["total_ah04f_2"].fillna(0)

    avg_value = res["total_ah04f_2"].mean()

    return pd.DataFrame({"average_value_wash_machine_stove": [avg_value]})