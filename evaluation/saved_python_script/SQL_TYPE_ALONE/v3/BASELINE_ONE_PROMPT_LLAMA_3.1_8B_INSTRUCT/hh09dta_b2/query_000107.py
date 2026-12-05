import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households whose "Last 5 years HH: lost total crop" is "Yes"
    df_lost_crop = df_se[df_se["se01e"] == 1]

    # Filter households whose "Sold good HH events" is "Sold any asset"
    df_sold_asset = df_se[df_se["se05_1b"] == 2]

    # Filter households whose "Age in which he arrived in house?" is greater than the average "Age in which he arrived in house?" 
    # (computed over all households whose "Last 5 years HH: lost total crop" is "No"; ignoring missing values)
    df_no_lost_crop = df_se[df_se["se01e"] == 3]
    avg_age = np.mean(df_no_lost_crop["vlh03"])
    df_arrived_after_avg_age = df_portad[df_portad["vlh03"] > avg_age]

    # Merge the three DataFrames
    df_result = pd.merge(df_lost_crop, df_sold_asset, on="folio")
    df_result = pd.merge(df_result, df_arrived_after_avg_age, on="folio")

    # Select the required columns
    df_result = df_result[["folio", "se01e", "se05_1b", "vlh03"]]

    return df_result