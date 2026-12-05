import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Households that produced/sold eggs in last 12 months
    df_inr_eggs = df_inr[df_inr["inr02d"] == 1][["folio", "inr04d"]]

    # Households that own poultry
    df_ah_poultry = df_ah[df_ah["ah03m"] == 1][["folio"]]

    # Merge to get households that satisfy both conditions
    df_merge = pd.merge(df_inr_eggs, df_ah_poultry, on="folio", how="inner")

    # Merge with portad to get State
    df_merge = pd.merge(df_merge, df_portad[["folio", "ent"]], on="folio", how="left")

    # Replace missing inr04d with 0
    df_merge["inr04d"] = df_merge["inr04d"].fillna(0)

    # Group by State and sum last month quantity sold: eggs
    state_sum = df_merge.groupby("ent", as_index=False)["inr04d"].sum()

    # Get top 5 states by sum
    top5 = state_sum.sort_values("inr04d", ascending=False).head(5)

    # Rename columns for clarity
    top5 = top5.rename(columns={"ent": "State", "inr04d": "Total_LastMonthEggsSold"})

    return top5.reset_index(drop=True)