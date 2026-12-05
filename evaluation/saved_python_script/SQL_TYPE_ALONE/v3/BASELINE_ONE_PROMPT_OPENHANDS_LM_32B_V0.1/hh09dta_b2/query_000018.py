import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Filter households that lost property due to natural disasters in the last 5 years
    lost_property_households = oaxaca_households[oaxaca_households["ls"] == '02']
    
    # Merge with crh table to get credit/loan information
    merged_df = pd.merge(lost_property_households, df_crh, on="folio")
    
    # Filter households that owe money in credit/loans
    owe_money_households = merged_df[merged_df["crh02_1"] == 1]
    
    # Calculate the average amount owed in credit/loans
    avg_amount_owed = owe_money_households["crh02_2"].mean()
    
    # Get the total number of such households
    total_households = len(owe_money_households)
    
    # Create a result dataframe
    result = pd.DataFrame({
        "average_amount_owed": [avg_amount_owed],
        "total_households": [total_households]
    })
    
    return result