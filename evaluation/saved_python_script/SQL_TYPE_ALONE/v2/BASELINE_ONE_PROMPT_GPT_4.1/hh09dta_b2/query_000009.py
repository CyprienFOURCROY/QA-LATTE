import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Step 1: For each household, sum "inr04f" (last month quantity sold: crafts), missing as 0
    crafts = df_inr[["folio", "inr04f"]].copy()
    crafts["inr04f"] = crafts["inr04f"].fillna(0)
    crafts_sum = crafts.groupby("folio", as_index=False)["inr04f"].sum()

    # Step 2: Compute average across households with total > 0
    crafts_gt0 = crafts_sum[crafts_sum["inr04f"] > 0]
    avg_crafts = crafts_gt0["inr04f"].mean()

    # Step 3: For each household, get its state
    # Each folio may appear multiple times in ii_portad, but state is per household
    folio_ent = df_portad[["folio", "ent"]].drop_duplicates("folio")
    crafts_sum = crafts_sum.merge(folio_ent, on="folio", how="left")

    # Step 4: For each state, find the highest total per household
    state_max = crafts_sum.groupby("ent", as_index=False)["inr04f"].max()

    # Step 5: Only include states whose highest > avg_crafts
    state_max = state_max[state_max["inr04f"] > avg_crafts]

    # Step 6: Sort from highest to lowest
    state_max = state_max.sort_values("inr04f", ascending=False)

    # Rename columns for clarity
    state_max = state_max.rename(columns={
        "ent": "State",
        "inr04f": "Highest total last month quantity sold: crafts (per household)"
    }).reset_index(drop=True)

    return state_max