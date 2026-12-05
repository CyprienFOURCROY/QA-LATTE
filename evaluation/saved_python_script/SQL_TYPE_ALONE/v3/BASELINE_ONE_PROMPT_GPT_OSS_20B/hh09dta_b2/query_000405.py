import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    # Filter households with Age Interviewed > 40
    filtered = df_portad[df_portad["edad"] > 40][["folio", "ent", "ls"]].copy()
    
    # Sum Value electronic device per household
    merged_ah = pd.merge(
        filtered,
        df_ah[["folio", "ls", "ah04e_2"]],
        on=["folio", "ls"],
        how="left"
    )
    merged_ah["ah04e_2"] = merged_ah["ah04e_2"].fillna(0)
    household_ah = (
        merged_ah.groupby("folio")["ah04e_2"]
        .sum()
        .reset_index(name="total_electronic_device")
    )
    
    # Sum Amount received directly Other Government Program per household
    merged_in = pd.merge(
        filtered,
        df_in[["folio", "ls", "in02a10"]],
        on=["folio", "ls"],
        how="left"
    )
    merged_in["in02a10"] = merged_in["in02a10"].fillna(0)
    household_in = (
        merged_in.groupby("folio")["in02a10"]
        .sum()
        .reset_index(name="total_other_gov_program")
    )
    
    # Combine household totals and add state
    household_totals = pd.merge(
        household_ah,
        household_in,
        on="folio",
        how="inner"
    )
    household_totals = pd.merge(
        household_totals,
        filtered[["folio", "ent"]].drop_duplicates(),
        on="folio",
        how="left"
    )
    
    # Compute averages per state
    result = (
        household_totals.groupby("ent")
        .agg(
            avg_value_electronic_device=("total_electronic_device", "mean"),
            avg_amount_other_gov_program=("total_other_gov_program", "mean")
        )
        .reset_index()
    )
    
    return result