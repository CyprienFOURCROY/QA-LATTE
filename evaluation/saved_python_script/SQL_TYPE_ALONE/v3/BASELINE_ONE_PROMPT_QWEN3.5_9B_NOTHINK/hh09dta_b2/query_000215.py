import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter portad: edad > 30
    df_portad_filtered = df_portad[df_portad['edad'] > 30]

    # Filter inr: inr02a == 1 (Yes) for dairy food
    df_inr_filtered = df_inr[df_inr['inr02a'] == 1]

    # Filter crh: crh01_1b == 2 (Bank)
    df_crh_filtered = df_crh[df_crh['crh01_1b'] == 2]

    # Merge all tables on 'folio'
    df_merged = df_portad_filtered.merge(df_inr_filtered, on='folio', how='inner')
    df_merged = df_merged.merge(df_crh_filtered, on='folio', how='inner')

    # Sort by 'edad' descending and take the top 10
    df_top_10 = df_merged.sort_values(by='edad', ascending=False).head(10)

    return df_top_10