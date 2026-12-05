import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Filter households whose "Last 5 years HH: lost total crop" is "Yes" or "No"
    yes_or_no_households = oaxaca_households[oaxaca_households["se01e"] != 3]
    
    # Filter households whose "Value pesos total debts + interests" is greater than the average
    # "Value pesos total debts + interests" (computed over all households whose "State" is "Oaxaca")
    oaxaca_crh = df_crh[df_crh["folio"].isin(oaxaca_households["folio"])]
    avg_crh04_2 = oaxaca_crh["crh04_2"].mean()
    greater_than_avg_households = yes_or_no_households[yes_or_no_households["crh04_2"].notna() & (yes_or_no_households["crh04_2"] > avg_crh04_2)]
    
    # Select required columns
    result = greater_than_avg_households[["folio", "crh04_2", "se01e"]]
    
    return result