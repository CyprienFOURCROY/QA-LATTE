import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Step 1: Households with "Number of times robbed in HH since 2005" >= 1
    vlh13a = df_vlh[["folio", "vlh13a"]].copy()
    vlh13a = vlh13a[vlh13a["vlh13a"].notna()]
    vlh13a = vlh13a[vlh13a["vlh13a"] >= 1]

    # Step 2: Compute average "vlh13a" over these households
    avg_vlh13a = vlh13a["vlh13a"].mean()

    # Step 3: Keep only those with "vlh13a" > average
    vlh13a_gt_avg = vlh13a[vlh13a["vlh13a"] > avg_vlh13a]

    # Step 4: Merge with inr02d ("Last 12 months HHM produce/sell egg")
    # inr02d: 1 = Yes, 3 = No
    inr = df_inr[["folio", "inr02d"]].copy()
    merged = pd.merge(vlh13a_gt_avg, inr, on="folio", how="inner")
    merged = merged[merged["inr02d"] == 1]

    # Step 5: Merge with ah04f_2 ("Value wash machine/stove")
    # There may be multiple rows per folio in ii_ah, so sum over folio
    ah = df_ah[["folio", "ah04f_2"]].copy()
    ah["ah04f_2"] = ah["ah04f_2"].fillna(0)
    ah_sum = ah.groupby("folio", as_index=False)["ah04f_2"].sum()

    merged = pd.merge(merged, ah_sum, on="folio", how="left")
    merged["ah04f_2"] = merged["ah04f_2"].fillna(0)

    # Step 6: Compute average total value
    avg_value = merged["ah04f_2"].mean() if not merged.empty else 0.0

    return pd.DataFrame({"average_value_wash_machine_stove": [avg_value]})