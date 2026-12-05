import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    # Filter for "HHM owns domestic appliance?" == Yes (ah03g == 1)
    # and "Value domestic appliance?" == Yes (ah04g_1 == 1)
    # and "Value domestic appliance" > 0 (ah04g_2 > 0)
    # and "HHM owns/shares non-ag business" == Yes (nna01 == 1)
    df_ah_filt = df_ah[
        (df_ah["ah03g"] == 1.0) &
        (df_ah["ah04g_1"] == 1.0) &
        (df_ah["ah04g_2"].notna()) &
        (df_ah["ah04g_2"] > 0)
    ][["folio", "ah04g_2"]]

    df_nna_filt = df_nna[df_nna["nna01"] == 1.0][["folio"]]

    # Merge to get only folios that satisfy all conditions
    df_merge = pd.merge(df_ah_filt, df_nna_filt, on="folio", how="inner")

    # Merge with portad to get State
    df_merge = pd.merge(df_merge, df_portad[["folio", "ent"]], on="folio", how="left")

    # Group by folio to get household-level value (sum in case of multiple individuals per household)
    df_household = df_merge.groupby(["folio", "ent"], as_index=False)["ah04g_2"].sum()

    # Now, for each State (ent), compute the average "Value domestic appliance" per household
    df_state_avg = df_household.groupby("ent", as_index=False)["ah04g_2"].mean()
    df_state_avg = df_state_avg.rename(columns={"ah04g_2": "avg_value_domestic_appliance"})

    # Compute the overall mean of these state averages (across states present in this filtered set)
    overall_mean = df_state_avg["avg_value_domestic_appliance"].mean()

    # Filter states whose average is greater than the overall mean
    df_result = df_state_avg[df_state_avg["avg_value_domestic_appliance"] > overall_mean]

    # Sort from highest to lowest average
    df_result = df_result.sort_values("avg_value_domestic_appliance", ascending=False).reset_index(drop=True)

    # Rename columns for clarity
    df_result = df_result.rename(columns={"ent": "State"})

    return df_result