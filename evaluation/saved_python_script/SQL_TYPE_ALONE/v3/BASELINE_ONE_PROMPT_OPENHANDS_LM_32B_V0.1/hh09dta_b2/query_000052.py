import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    
    # Filter households with "Total debts + interests" as "Value" and "HHM owns/shares non-ag business" as "No"
    no_business_debt = df_crh[df_crh["crh04_1"] == 1].merge(
        df_nna[df_nna["nna01"] == 2], on="folio"
    )
    
    # Calculate the average "Value pesos total debts + interests" for households without non-ag business
    avg_debt_no_business = no_business_debt["crh04_2"].mean()
    
    # Filter households with "Total debts + interests" as "Value" and "HHM owns/shares non-ag business" as "Yes"
    yes_business_debt = df_crh[df_crh["crh04_1"] == 1].merge(
        df_nna[df_nna["nna01"] == 1], on="folio"
    )
    
    # Filter households with "Value pesos total debts + interests" greater than the average
    result = yes_business_debt[yes_business_debt["crh04_2"] > avg_debt_no_business]
    
    # Select required columns
    result = result[["folio", "crh04_2", "nna01"]]
    
    # Rename columns for clarity
    result.columns = ["Household ID", "Value pesos total debts + interests", "HHM owns/shares non-ag business"]
    
    return result