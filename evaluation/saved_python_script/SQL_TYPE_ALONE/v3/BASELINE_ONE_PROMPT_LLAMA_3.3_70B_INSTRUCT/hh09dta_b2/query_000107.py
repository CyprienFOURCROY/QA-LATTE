import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]

    # Filter households whose "Last 5 years HH: lost total crop" is "Yes"
    df_se_filtered = df_se[df_se["se01e"] == 1]

    # Filter households whose "Sold good HH events" is "Sold any asset"
    df_se_filtered = df_se_filtered[df_se_filtered["se05_1b"] == 2]

    # Filter households whose "Last 5 years HH: lost total crop" is "No"
    df_se_avg = df_se[df_se["se01e"] == 3]

    # Compute average "Age in which he arrived in house?" (ignoring missing values)
    avg_age = df_se_avg["vlh03"].dropna().mean()

    # Filter households whose "Age in which he arrived in house?" is greater than the average
    df_vlh_filtered = df_vlh[df_vlh["vlh03"] > avg_age]

    # Merge the two filtered DataFrames
    df_result = pd.merge(df_se_filtered, df_vlh_filtered, on="folio")

    # Select the required columns
    df_result = df_result[["folio", "se01e", "se05_1b", "vlh03"]]

    return df_result