import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # 1. Filter Oaxaca in portad
    df_oax = df_portad[df_portad["ent"] == 20.0].copy()

    # 2. Compute average age for Oaxaca
    avg_age = df_oax["edad"].mean()

    # 3. Keep only those with edad > avg_age
    df_oax = df_oax[df_oax["edad"] > avg_age]

    # 4. Merge with ii_nna on folio, keep nna01 == 1 (Yes)
    df_merged = pd.merge(df_oax, df_nna[["folio", "nna01"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["nna01"] == 1.0]

    # 5. Merge with ii_crh on folio, keep crh02_1 == 1 (Value) or 2 (Did not incur debts)
    df_merged = pd.merge(df_merged, df_crh[["folio", "crh02_1"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["crh02_1"].isin([1.0, 2.0])]

    # 6. Merge with ii_vlh on folio, keep vlh04 == 1 (Very safe) or 2 (Safe)
    df_merged = pd.merge(df_merged, df_vlh[["folio", "vlh04"]], on="folio", how="inner")
    df_merged = df_merged[df_merged["vlh04"].isin([1.0, 2.0])]

    # 7. For each value of crh02_1, count number of households
    counts = df_merged["crh02_1"].value_counts().sort_values(ascending=False)

    # 8. Map crh02_1 values to their meaning
    crh02_1_map = {1.0: "Value", 2.0: "Did not incur debts in the last 12 months", 8.0: "DK"}
    counts = counts.rename(index=crh02_1_map)

    # 9. Prepare output DataFrame
    result = counts.reset_index()
    result.columns = ["Last 12 months money owed credit/loans", "num_households"]

    return result