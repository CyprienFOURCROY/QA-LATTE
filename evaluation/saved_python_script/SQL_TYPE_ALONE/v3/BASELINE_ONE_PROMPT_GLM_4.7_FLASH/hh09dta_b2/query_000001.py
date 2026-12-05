import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households with Parcels/Owned Land = Yes (su021 == 1)
    owned_land = df_su[df_su["su021"] == 1.0]

    # Filter households with Value pesos total debts + interests > 5000
    high_debt = df_crh[df_crh["crh04_2"] > 5000]

    # Merge owned_land and high_debt on folio
    merged = pd.merge(owned_land, high_debt, on="folio", how="inner")

    # Merge with portad to get State (ent)
    final_df = pd.merge(merged, df_portad, on="folio", how="inner")

    # Group by State (ent) and calculate average crh04_2 and count
    # Ignore missing values (NaN) - pandas mean() does this by default
    grouped = final_df.groupby("ent")["crh04_2"].agg(["mean", "count"]).reset_index()

    # Filter for average > 5000
    filtered = grouped[grouped["mean"] > 5000]

    # Sort by average descending and take top 5
    top_5 = filtered.sort_values(by="mean", ascending=False).head(5)

    # Rename columns for the final output
    result = top_5.rename(columns={
        "ent": "State",
        "mean": "Average_Debts",
        "count": "Count"
    })

    return result