import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Merge with vlh table to get robbery information
    merged_oaxaca = oaxaca_households.merge(df_vlh, on=["folio", "ls"])
    
    # Calculate the average total times entered rob house/business/parcel for Oaxaca
    avg_robberies = merged_oaxaca["vlh18"].mean()
    
    # Filter households with total times entered rob house/business/parcel greater than the average
    result = merged_oaxaca[merged_oaxaca["vlh18"] > avg_robberies]
    
    # Select required columns
    result = result[["folio", "ent", "edad", "vlh18", "vlh04"]]
    
    # Rename columns for clarity
    result.columns = ["Household ID", "State", "Age Interviewed", "Total times entered rob house/business/parcel", "Feel safe at home?"]
    
    return result