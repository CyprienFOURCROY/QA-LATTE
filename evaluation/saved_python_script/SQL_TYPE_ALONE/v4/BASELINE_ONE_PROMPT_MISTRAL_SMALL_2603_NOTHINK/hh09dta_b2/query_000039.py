import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households where HHM owns domestic appliance (ah03g == 1)
    owns_domestic_appliance = df_ah[df_ah['ah03g'] == 1.0]['folio'].unique()

    # Calculate average of su022 (Parcels/someone else's land) for these households
    avg_su022 = df_ah[df_ah['folio'].isin(owns_domestic_appliance)]['ah04g_2'].mean()

    # Filter households where su022 > avg_su022 and vlh14 == 1 (Entered force rob in business is Yes)
    filtered_folios = df_ah[
        (df_ah['ah04g_2'] > avg_su022) &
        (df_ah['folio'].isin(df_vlh[df_vlh['vlh14'] == 1.0]['folio'].unique())
    ]['folio'].unique()

    # Count the number of such households
    result = len(filtered_folios)

    return pd.DataFrame({"total_households": [result]})