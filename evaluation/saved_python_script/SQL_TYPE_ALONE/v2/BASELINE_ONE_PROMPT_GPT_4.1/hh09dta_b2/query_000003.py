import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Merge all three tables on folio and ls (for ah and portad), and folio (for vlh)
    # First, filter df_ah for "Value electronic device?" == Yes (ah04e_1 == 1) and "Value electronic device" > 0
    df_ah_filt = df_ah[(df_ah["ah04e_1"] == 1.0) & (df_ah["ah04e_2"] > 0)]

    # Merge with portad to get age and state
    df_merged = pd.merge(
        df_ah_filt,
        df_portad[["folio", "ls", "edad", "ent"]],
        on=["folio", "ls"],
        how="inner"
    )

    # Keep only age >= 18
    df_merged = df_merged[df_merged["edad"] >= 18]

    # Merge with vlh to get "Total times entered rob house/business/parcel since 2005" (vlh18a)
    df_merged = pd.merge(
        df_merged,
        df_vlh[["folio", "vlh18a"]],
        on="folio",
        how="inner"
    )

    # Keep only vlh18a == 0.0 (must be exactly 0)
    df_merged = df_merged[df_merged["vlh18a"] == 0.0]

    # Now, for these households, compute the average "Value electronic device" (ah04e_2)
    overall_avg = df_merged["ah04e_2"].mean()

    # Group by "State" (ent), compute average "Value electronic device" and count
    state_stats = (
        df_merged.groupby("ent")
        .agg(avg_value_electronic_device=("ah04e_2", "mean"), num_households=("folio", "count"))
        .reset_index()
    )

    # Keep only states with avg > overall_avg
    state_stats = state_stats[state_stats["avg_value_electronic_device"] > overall_avg]

    # Get top 10 by avg_value_electronic_device
    state_stats = state_stats.sort_values(
        by="avg_value_electronic_device", ascending=False
    ).head(10)

    # Rename columns for clarity
    state_stats = state_stats.rename(
        columns={
            "ent": "State",
            "avg_value_electronic_device": "Average Value Electronic Device",
            "num_households": "Number of Households"
        }
    )

    # Reset index for clean output
    state_stats = state_stats.reset_index(drop=True)

    return state_stats