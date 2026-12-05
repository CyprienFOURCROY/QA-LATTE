import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter ii_crh: "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    # and "Last 12 months money value in pesos owed credit/loans" > 0 (crh02_2 > 0)
    mask_crh = (df_crh["crh02_1"] == 1.0) & (df_crh["crh02_2"] > 0)
    df_crh_filtered = df_crh[mask_crh].copy()

    # Filter ii_in: "Last 12 months amount received scholarship not progresa?" is "Value in pesos" (in01b_1 == 1)
    mask_in = df_in["in01b_1"] == 1.0
    df_in_filtered = df_in[mask_in].copy()

    # Merge the two filtered datasets on 'folio'
    df_merged = df_crh_filtered.merge(df_in_filtered, on="folio", how="inner")

    # Merge with ii_portad to get 'edad' and 'ent'
    df_final = df_merged.merge(df_portad, on="folio", how="left")

    # Filter for 'ent' (State) where average 'edad' > 40
    # First, calculate group averages
    agg_df = df_final.groupby("ent").agg(
        avg_edad=("edad", "mean"),
        total_crh02_2=("crh02_2", "sum")
    ).reset_index()

    # Filter groups where avg_edad > 40
    df_filtered_states = agg_df[agg_df["avg_edad"] > 40].copy()

    # Sort by total_crh02_2 descending and take top 5
    df_top5 = df_filtered_states.sort_values(by="total_crh02_2", ascending=False).head(5)

    # Select and rename columns for output
    result = df_top5[["ent", "total_crh02_2", "avg_edad"]].copy()
    result.columns = ["State", "total_last_12_months_money_owed_credit_loans", "average_age_interviewed"]

    return result