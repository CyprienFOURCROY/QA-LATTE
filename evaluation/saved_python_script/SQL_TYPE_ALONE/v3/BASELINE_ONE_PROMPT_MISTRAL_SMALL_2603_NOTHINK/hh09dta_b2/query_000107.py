import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]

    # Merge portad and se on folio
    merged = pd.merge(df_portad, df_se, on="folio", how="inner")

    # Filter for households where "Last 5 years HH: lost total crop" is "Yes"
    lost_crop_yes = merged[merged["se01e"] == 1.0]

    # Filter for households where "Sold good HH events" is "Sold any asset"
    sold_asset = lost_crop_yes[lost_crop_yes["se05_1b"] == 2.0]

    # Compute average "Age in which he arrived in house?" for households where "Last 5 years HH: lost total crop" is "No"
    lost_crop_no = merged[merged["se01e"] == 3.0]
    avg_arrival_age = lost_crop_no["vlh03"].mean()

    # Filter for households where "Age in which he arrived in house?" > average
    result = sold_asset[sold_asset["vlh03"] > avg_arrival_age]

    # Select required columns
    output = result[["folio", "se01e", "se05_1b", "vlh03"]]

    # Rename columns for clarity
    output.columns = ["Household ID", "Last 5 years HH: lost total crop", "Sold good HH events", "Age in which he arrived in house?"]

    return output