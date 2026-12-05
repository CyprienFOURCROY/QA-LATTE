import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households whose "Which type of institution HHM have savings: Bank" is "Bank"
    bank_households = df_in[df_in["crh01_1b"] == 2]
    
    # Filter households whose "Age Interviewed" is greater than 35
    older_households = bank_households[bank_households["ent"] > 35]
    
    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    paid_value_households = older_households[older_households["crh03_1"] == 1]
    
    # Compute the average "Value money paid in pesos last 12 months"
    avg_paid_value = paid_value_households["crh03_2"].mean()
    
    # Filter households whose "Value money paid in pesos last 12 months" is less than the average
    less_than_avg_paid_value_households = paid_value_households[paid_value_households["crh03_2"] < avg_paid_value]
    
    # Select the required columns
    result = less_than_avg_paid_value_households[["folio", "edad", "ent", "crh03_2"]]
    
    return result