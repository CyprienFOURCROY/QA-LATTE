import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Merge tables to get households where HHM owns/shares non-ag business
    merged = pd.merge(df_nna, df_portad, on="folio", how="inner")
    nna_yes = merged[merged["nna01"] == 1.0]

    # Merge with ii_in to get the amount received from Other Government Program
    merged_in = pd.merge(nna_yes, df_in, on="folio", how="inner")

    # Calculate total amount received (missing values count as 0)
    merged_in["in02a10_total"] = merged_in["in02a10"].fillna(0)

    # Group by state and calculate total amount and count
    grouped = merged_in.groupby("ent").agg(
        total_amount=("in02a10_total", "sum"),
        count=("folio", "size")
    ).reset_index()

    # Filter households with total amount >= 10000
    filtered = grouped[grouped["total_amount"] >= 10000]

    # Sort by total amount descending
    result = filtered.sort_values("total_amount", ascending=False)

    # Rename columns for clarity
    result = result.rename(columns={
        "ent": "State",
        "total_amount": "Total Amount received directly Other Government Program",
        "count": "Number of Households"
    })

    return result[["State", "Total Amount received directly Other Government Program", "Number of Households"]]