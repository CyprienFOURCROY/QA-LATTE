import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]
    
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]
    
    # Filter for "Last 5 years HH: lost viv/neg natural disaster" == Yes
    # In ii_se, se01d is this variable. Value 1 means Yes.
    # We need to join with ii_se to get this info.
    df_se = tables["ii_se"]
    df_oaxaca_se = df_oaxaca.merge(df_se, on='folio', how='inner')
    df_disaster = df_oaxaca_se[df_oaxaca_se['se01d'] == 1.0]
    
    # Filter for "Last 12 months money owed credit/loans" == Value
    # In ii_crh, crh02_1 is this variable. Value 1 means Value.
    df_crh = tables["ii_crh"]
    df_final = df_disaster.merge(df_crh, on='folio', how='inner')
    df_debt = df_final[df_final['crh02_1'] == 1.0]
    
    # Calculate average of "Last 12 months money value in pesos owed credit/loans"
    # This is column crh02_2. Ignore missing values (NaN).
    avg_debt = df_debt['crh02_2'].mean()
    
    # Count total number of households
    count = len(df_debt)
    
    return pd.DataFrame({
        "average_debt": [avg_debt],
        "count": [count]
    })