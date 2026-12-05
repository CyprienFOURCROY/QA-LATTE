import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Filter households in Oaxaca (state code 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Merge with household assets and keep those that own a motor vehicle (ah03d == 1)
    df_merged = pd.merge(df_oaxaca, df_ah, on="folio", how="inner")
    df_merged = df_merged[df_merged["ah03d"] == 1]
    
    # Keep one row per household to avoid double counting
    df_merged = df_merged.drop_duplicates(subset="folio")
    
    # Merge with credit history and filter for households that reported a value for payments
    df_final = pd.merge(df_merged, df_crh, on="folio", how="inner")
    df_final = df_final[df_final["crh03_1"] == 1]
    
    # Compute the average of the payment amounts, ignoring missing values
    avg_value = df_final["crh03_2"].mean()
    
    return pd.DataFrame({"average_value_money_paid": [avg_value]})