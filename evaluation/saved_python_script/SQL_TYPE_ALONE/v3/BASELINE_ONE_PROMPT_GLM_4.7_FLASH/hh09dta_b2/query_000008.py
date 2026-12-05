import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter ii_portad: State is Oaxaca (Code 20)
    mask_portad = df_portad['ent'] == 20.0
    df_portad_filtered = df_portad[mask_portad]

    # Filter ii_ah: HHM owns living house? (Code 1)
    mask_ah = df_ah['ah03a'] == 1.0
    df_ah_filtered = df_ah[mask_ah]

    # Filter ii_crh: Last 12 months money owed credit/loans (Code 2)
    mask_crh = df_crh['crh02_1'] == 2.0
    df_crh_filtered = df_crh[mask_crh]

    # Merge on folio
    merged = pd.merge(df_portad_filtered, df_ah_filtered, on='folio', how='inner')
    merged = pd.merge(merged, df_crh_filtered, on='folio', how='inner')

    # Calculate average age
    avg_age = merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})