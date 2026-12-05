import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter: "Last 12 months HHM produce/sell dairy food" == "Yes" (inr02a == 1)
    df_inr_filt = df_inr[df_inr["inr02a"] == 1]

    # Filter: "Last 12 months money owed credit/loans" == "Value" (crh02_1 == 1)
    df_crh_filt = df_crh[df_crh["crh02_1"] == 1]

    # Merge on folio to get intersection
    df_merge = pd.merge(df_inr_filt[["folio"]], df_crh_filt[["folio", "crh04_2"]], on="folio", how="inner")

    # Merge with portad to get State
    df_merge = pd.merge(df_merge, df_portad[["folio", "ent"]], on="folio", how="left")

    # Only keep rows with non-missing crh04_2 (Value pesos total debts + interests)
    df_merge = df_merge[~df_merge["crh04_2"].isna()]

    # Compute overall average
    overall_avg = df_merge["crh04_2"].mean()

    # Compute average by State (ent)
    state_avg = df_merge.groupby("ent")["crh04_2"].mean()

    # Filter states with avg > overall_avg
    state_avg = state_avg[state_avg > overall_avg]

    # Get top 5 states by average
    top5 = state_avg.sort_values(ascending=False).head(5)

    # Prepare output
    result = pd.DataFrame({
        "State": top5.index.astype(int),
        "avg_Value_pesos_total_debts_interests": top5.values
    })

    return result.reset_index(drop=True)