import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter for State == 20 (Oaxaca)
    # Note: The schema shows 'ent' as float32, but metadata says 20 is Oaxaca.
    # We assume the value 20.0 in the float column corresponds to Oaxaca.
    mask_state = df_portad['ent'] == 20.0

    # Filter for HHM owns living house? == Yes (1)
    # Column 'ah03a' in ii_ah
    mask_house = df_ah['ah03a'] == 1.0

    # Filter for Last 12 months money owed credit/loans == "Did not incur debts in the last 12 months"
    # Column 'crh02_1' in ii_crh. Metadata says value 2 corresponds to this text.
    mask_debt = df_crh['crh02_1'] == 2.0

    # Combine masks
    # We need to join on 'folio' first to ensure we are looking at the same household
    # across tables.
    
    # Join portad and ah on folio
    df_joined_1 = df_portad[mask_state].merge(
        df_ah[mask_house][['folio', 'edad', 'ah03a']], 
        on='folio', 
        how='inner'
    )
    
    # Join with crh on folio
    df_final = df_joined_1.merge(
        df_crh[mask_debt][['folio', 'crh02_1']], 
        on='folio', 
        how='inner'
    )
    
    # Calculate average age
    if len(df_final) == 0:
        return pd.DataFrame({"average_age": [np.nan]})
    
    avg_age = df_final['edad'].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})