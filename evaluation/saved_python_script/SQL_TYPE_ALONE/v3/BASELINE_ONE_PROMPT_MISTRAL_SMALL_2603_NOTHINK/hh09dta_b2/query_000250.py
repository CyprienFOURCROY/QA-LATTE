import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with vlh to get safety at home info
    merged_vlh = pd.merge(oaxaca_households, df_vlh, on='folio', how='inner')
    safe_households = merged_vlh[merged_vlh['vlh04'].isin([1.0, 2.0])]

    # Merge with nna to get non-ag business ownership info
    merged_nna = pd.merge(safe_households, df_nna, on='folio', how='inner')
    final_households = merged_nna[merged_nna['nna01'] == 2.0]

    # Calculate average age
    avg_age = final_households['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})