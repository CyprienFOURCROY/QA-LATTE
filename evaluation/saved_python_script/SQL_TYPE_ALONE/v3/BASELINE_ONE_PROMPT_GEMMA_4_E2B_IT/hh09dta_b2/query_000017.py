import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # 1. Identify households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    if oaxaca_households.empty:
        return pd.DataFrame({"folio": [], "vlh18a": []})

    # 2. Filter ii_vlh for Oaxaca households
    df_vlh_oaxaca = df_vlh[df_vlh['folio'].isin(oaxaca_households['folio'])]

    if df_vlh_oaxaca.empty:
        return pd.DataFrame({"folio": [], "vlh18a": []})

    # 3. Calculate the average 'vlh18a' for Oaxaca households
    avg_vlh18a = df_vlh_oaxaca['vlh18a'].mean()

    # 4. Filter households where 'vlh18a' is greater than the average
    result_df = df_vlh_oaxaca[df_vlh_oaxaca['vlh18a'] > avg_vlh18a]

    # 5. Select required columns
    output = result_df[['folio', 'vlh18a']].copy()

    return output