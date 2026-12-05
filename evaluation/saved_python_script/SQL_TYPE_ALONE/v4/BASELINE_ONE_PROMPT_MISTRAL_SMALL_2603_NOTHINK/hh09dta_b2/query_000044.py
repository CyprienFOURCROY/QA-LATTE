import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business is "Yes"
    nna_yes = df_nna[df_nna["nna01"] == 1.0]

    # Filter households where HHM use a plot/land for showing/farming/vegetable is "Yes"
    su_yes = df_su[df_su["su01"] == 1.0]

    # Merge these two conditions
    merged_nna_su = pd.merge(nna_yes, su_yes, on="folio", how="inner")

    # Filter households where "How much money has the household paid in the last 12 months" is not missing
    crh_filtered = df_crh[df_crh["crh03_1"].isin([1.0, 2.0, 3.0])]

    # Merge with the previous result
    merged_all = pd.merge(merged_nna_su, crh_filtered, on="folio", how="inner")

    # Filter for "People locality trustworthy?" (vlh01n) not missing
    vlh_filtered = df_vlh[~df_vlh["vlh01n"].isna()]

    # Merge to get the trustworthy column
    final_merged = pd.merge(merged_all, vlh_filtered[["folio", "vlh01n"]], on="folio", how="inner")

    # Group by "People locality trustworthy?" (vlh01n)
    grouped = final_merged.groupby("vlh01n").agg(
        num_households=("folio", "nunique"),
        num_with_value=("crh03_2", lambda x: x.notna().sum()),
        avg_value=("crh03_2", lambda x: x.mean() if x.notna().any() else np.nan)
    ).reset_index()

    # Sort by number of households ascending
    result = grouped.sort_values("num_households").reset_index(drop=True)

    return result