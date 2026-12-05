import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households that own/share non-ag business
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Merge with portad to get state information
    df_merged = pd.merge(df_nna_filtered, df_portad, on="folio")

    # Merge with in to get the amount received from other government programs
    df_final = pd.merge(df_merged, df_in, on="folio")

    # Fill missing values with 0 for the amount column
    df_final["in02a10"] = df_final["in02a10"].fillna(0)

    # Group by state and calculate total amount and count
    result = (
        df_final.groupby("ent")
        .agg({"in02a10": "sum", "folio": "count"})
        .reset_index()
        .rename(columns={"in02a10": "total_amount", "folio": "household_count"})
    )

    # Filter out states where total amount is less than 10000
    result = result[result["total_amount"] >= 10000]

    # Sort by total amount in descending order
    result = result.sort_values(by="total_amount", ascending=False)

    return result