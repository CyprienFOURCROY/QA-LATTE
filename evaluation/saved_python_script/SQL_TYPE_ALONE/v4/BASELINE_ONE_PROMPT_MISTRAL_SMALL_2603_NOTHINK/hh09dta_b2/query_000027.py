import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns electronic device (ah03e == 1)
    owns_electronic = df_ah[df_ah['ah03e'] == 1.0]

    # Filter households where Last 5 years HH: lost viv/neg natural disaster is No (se01d == 3)
    # First, we need to join with ii_se table to get se01d
    df_se = tables["ii_se"]
    merged_se = pd.merge(owns_electronic, df_se, on='folio', how='inner')
    no_natural_disaster = merged_se[merged_se['se01d'] == 3.0]

    # Filter households where # Parcels/someone else's land is greater than 0 (su022 > 0)
    df_su = tables["ii_su"]
    merged_su = pd.merge(no_natural_disaster, df_su, on='folio', how='inner')
    parcels_gt_zero = merged_su[merged_su['su022'] > 0]

    # Now get the nna02 values from ii_nna for these households
    merged_nna = pd.merge(parcels_gt_zero, df_nna, on='folio', how='inner')

    # Calculate average of nna02 (ignoring missing values)
    avg_nna02 = merged_nna['nna02'].mean()

    # Count number of households with recorded nna02 (non-missing)
    count_recorded = merged_nna['nna02'].notna().sum()

    return pd.DataFrame({
        "average_nna02": [avg_nna02],
        "count_households": [count_recorded]
    })