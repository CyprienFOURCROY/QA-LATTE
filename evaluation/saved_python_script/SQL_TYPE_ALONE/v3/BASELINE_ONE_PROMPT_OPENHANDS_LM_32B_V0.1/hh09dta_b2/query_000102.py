import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the relevant tables
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Merge with CRH table to get debt information
    merged_df = pd.merge(oaxaca_households, df_crh, on="folio")
    
    # Filter households with value in crh02_1 and crh04_2 > 0
    filtered_df = merged_df[(merged_df["crh02_1"] == 1) & (merged_df["crh04_2"] > 0)]
    
    # Calculate the average of crh04_2
    avg_debt = filtered_df["crh04_2"].mean()
    
    # Filter households with crh04_2 greater than the average
    result_df = filtered_df[filtered_df["crh04_2"] > avg_debt]
    
    # Sort by crh04_2 in descending order
    result_df = result_df.sort_values(by="crh04_2", ascending=False)
    
    # Select the required columns
    final_result = result_df[["folio", "crh04_2"]]
    
    return final_result