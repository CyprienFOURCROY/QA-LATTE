import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter for savings type "Bank" (code 2)
    df_bank = df_crh[df_crh["crh01_1b"] == 2.0]
    
    # Filter for "How much money has the household paid in the last 12 months" is "Value" (code 1)
    df_paid_value = df_crh[df_crh["crh03_1"] == 1.0]
    
    # Calculate average "Value money paid in pesos last 12 months" (crh03_2) for households with paid_value == 1
    # Ignoring missing values (NaN)
    avg_paid = df_paid_value["crh03_2"].mean()
    
    # Filter df_bank for age > 35 and paid amount < average
    # Join with portad to get edad and ent
    df_filtered = df_bank.merge(df_portad, on="folio", how="inner")
    
    # Apply filters
    result = df_filtered[
        (df_filtered["edad"] > 35) & 
        (df_filtered["crh03_2"] < avg_paid)
    ]
    
    # Select required columns and rename
    result = result.rename(columns={
        "folio": "Household ID",
        "edad": "Age Interviewed",
        "ent": "State",
        "crh03_2": "Value money paid in pesos last 12 months"
    })
    
    return result