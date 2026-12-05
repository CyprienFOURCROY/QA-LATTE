import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Filter households with non-ag business ownership
    df_nna_yes = df_nna[df_nna["nna01"] == 1].copy()

    # Sum electronic device values per household
    df_ah_sum = (
        df_ah.groupby("folio")["ah04e_2"]
        .sum(min_count=1)
        .reset_index()
        .rename(columns={"ah04e_2": "total_value_electronic_device"})
    )

    # Sum dairy product quantity sold per household
    df_inr_sum = (
        df_inr.groupby("folio")["inr03a"]
        .sum(min_count=1)
        .reset_index()
        .rename(columns={"inr03a": "total_last12_qty_dairy"})
    )

    # Merge data
    df = df_nna_yes.merge(df_portad[["folio", "edad"]], on="folio", how="left")
    df = df.merge(df_ah_sum, on="folio", how="left")
    df = df.merge(df_inr_sum, on="folio", how="left")

    # Replace missing sums with 0
    df["total_value_electronic_device"] = df["total_value_electronic_device"].fillna(0)
    df["total_last12_qty_dairy"] = df["total_last12_qty_dairy"].fillna(0)

    # Select and rename columns
    result = df[
        [
            "folio",
            "edad",
            "total_value_electronic_device",
            "total_last12_qty_dairy",
            "nna02",
        ]
    ].rename(
        columns={
            "folio": "Household ID",
            "edad": "Age Interviewed",
            "total_value_electronic_device": "Value electronic device",
            "total_last12_qty_dairy": "Last 12 months quantity sold: dairy products",
            "nna02": "Last 12 months number non-ag business owned/shared",
        }
    )

    return result