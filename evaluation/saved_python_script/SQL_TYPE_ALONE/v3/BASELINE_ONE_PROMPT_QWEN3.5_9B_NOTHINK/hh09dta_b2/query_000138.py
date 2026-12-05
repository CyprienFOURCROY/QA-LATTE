import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter portad for State == 20 (Oaxaca)
    # Note: 'ent' is float32, so we compare with 20.0 or cast to int
    df_portad_filtered = df_portad[df_portad['ent'] == 20.0]

    # Filter ah for HHM owns motor vehicle? == 1 (Yes)
    # 'ah03d' is float32
    df_ah_filtered = df_ah[df_ah['ah03d'] == 1.0]

    # Filter crh for "How much money has the household paid in the last 12 months" == "Value"
    # Column 'crh03_1' has values: 1: Value, 2: Did not pay..., 3: Do not have debts, 8: DK
    # We need value == 1
    df_crh_filtered = df_crh[df_crh['crh03_1'] == 1.0]

    # Merge the three tables on 'folio' and 'ls'
    # First merge portad and ah
    df_1 = df_portad_filtered.merge(df_ah_filtered, on=['folio', 'ls'], how='inner')
    
    # Then merge with crh
    df_final = df_1.merge(df_crh_filtered, on=['folio', 'ls'], how='inner')

    # Select the target column
    target_col = 'crh03_2'
    
    # Drop NaN values in the target column
    df_clean = df_final.dropna(subset=[target_col])

    # Calculate average
    if len(df_clean) == 0:
        avg_value = np.nan
    else:
        avg_value = df_clean[target_col].mean()

    return pd.DataFrame({"average_money_paid": [avg_value]})