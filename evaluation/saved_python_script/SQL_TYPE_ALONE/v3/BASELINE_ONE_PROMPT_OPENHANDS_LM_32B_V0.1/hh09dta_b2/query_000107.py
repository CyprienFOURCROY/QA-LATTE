import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households with "Last 5 years HH: lost total crop" is "Yes"
    lost_crop_yes = df_se[df_se["se01e"] == 1]
    
    # Filter households with "Last 5 years HH: lost total crop" is "No"
    lost_crop_no = df_se[df_se["se01e"] == 3]
    
    # Calculate the average "Age in which he arrived in house?" for households with "Last 5 years HH: lost total crop" is "No"
    avg_arrival_age = lost_crop_no.merge(df_vlh, on="folio")["vlh03"].mean()
    
    # Filter households with "Sold good HH events" is "Sold any asset"
    sold_asset = df_se[df_se["se05_1b"] == 2]
    
    # Merge the filtered DataFrames
    result = lost_crop_yes.merge(sold_asset, on="folio").merge(df_vlh, on="folio")
    
    # Filter households with "Age in which he arrived in house?" greater than the average
    result = result[result["vlh03"] > avg_arrival_age]
    
    # Select the required columns
    result = result[["folio", "se01e", "se05_1b", "vlh03"]]
    
    # Rename columns for clarity
    result.columns = ["Household ID", "Last 5 years HH: lost total crop", "Sold good HH events", "Age in which he arrived in house?"]
    
    return result