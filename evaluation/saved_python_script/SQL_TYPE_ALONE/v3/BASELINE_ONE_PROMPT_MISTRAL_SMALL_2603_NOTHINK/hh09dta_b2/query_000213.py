import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns motor car (ah03d1 == 1)
    owns_car = df_ah[df_ah['ah03d1'] == 1.0]

    # Merge with portad to get age information
    merged = pd.merge(owns_car, df_portad, on=['folio', 'ls'], how='inner')

    # Filter for households with amount received directly Other Government Program > 0
    # Check both in01a10_2 (direct amount) and in02a10 (direct amount received)
    gov_prog = df_in[(df_in['in02a10'] > 0) | (df_in['in01a10_2'] > 0)]

    # Merge with the previous result
    final = pd.merge(merged, gov_prog, on=['folio', 'ls'], how='inner')

    # Calculate average age
    avg_age = final['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})