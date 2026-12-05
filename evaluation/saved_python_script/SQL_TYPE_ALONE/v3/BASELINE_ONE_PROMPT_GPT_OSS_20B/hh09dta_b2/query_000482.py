import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Filter households with Total debts + interests = Value
    mask_crh_value = (df_crh["crh04_1"] == 1) & (~df_crh["crh04_2"].isna())
    crh_value_df = df_crh.loc[mask_crh_value, ["folio", "crh04_2"]]
    
    # Compute average Value pesos total debts + interests
    avg_crh04_2 = crh_value_df["crh04_2"].mean()
    
    # Filter households where HHM owns motor vehicle (Yes)
    mask_ah_motor = (df_ah["ah03d"] == 1)
    ah_motor_df = df_ah.loc[mask_ah_motor, ["folio"]]
    
    # Merge to get crh04_2 for those households
    merged_df = pd.merge(ah_motor_df, crh_value_df, on="folio", how="inner")
    
    # Keep those with crh04_2 greater than average
    result_df = merged_df.loc[merged_df["crh04_2"] > avg_crh04_2, ["folio", "crh04_2"]]
    
    return result_df.reset_index(drop=True)