import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Filter households whose "Total debts + interests" is "Value" and whose "Value pesos total debts + interests" is greater than 0
    df_crh_filtered = df_crh[(df_crh["crh04_1"] == 1) & (df_crh["crh04_2"] > 0)]

    # Merge the filtered households from both tables
    df_merged = pd.merge(df_nna_filtered, df_crh_filtered, on="folio")

    # Filter households whose "Age Interviewed" is at least 30
    df_portad_filtered = df_portad[df_portad["edad"] >= 30]
    df_merged_filtered = pd.merge(df_merged, df_portad_filtered, on="folio")

    # Group by "State" and calculate the average "Value pesos total debts + interests" and the number of households
    df_grouped = df_merged_filtered.groupby("ent")["crh04_2"].agg(["mean", "count"]).reset_index()

    # Sort the groups by the average "Value pesos total debts + interests" in descending order and select the top 10
    df_sorted = df_grouped.sort_values(by="mean", ascending=False).head(10)

    return df_sorted