import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_value = df_crh[df_crh["crh03_1"] == 1]

    # Compute average "Value money paid in pesos last 12 months" (ignoring missing values)
    avg_crh03_2 = np.nanmean(df_crh_value["crh03_2"])

    # Filter households whose "Value money paid in pesos last 12 months" is greater than the average
    df_crh_greater_avg = df_crh_value[df_crh_value["crh03_2"] > avg_crh03_2]

    # Merge the filtered households with the "Household ID" from df_portad
    df_merge = pd.merge(df_crh_greater_avg, df_portad, on="folio")

    # Select the required columns
    df_result = df_merge[["folio", "crh03_2"]]

    return df_result