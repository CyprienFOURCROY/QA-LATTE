import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households where Individual ID is "01"
    portad_ls01 = df_portad[df_portad['ls'] == '01']

    # Merge with nna to get non-ag business ownership info
    merged = pd.merge(portad_ls01, df_nna, on='folio', how='left')

    # Filter for households where HHM owns/shares non-ag business (nna01 == 1)
    owns_business = merged[merged['nna01'] == 1.0]

    # Calculate average age of these households
    avg_age = owns_business['edad'].mean()

    # Filter households where Individual ID is "01", Age > avg_age, and nna01 == 1
    result = portad_ls01[
        (portad_ls01['edad'] > avg_age) &
        (portad_ls01['folio'].isin(owns_business['folio']))
    ]

    # Select required columns and rename for output
    result = result[['folio', 'ent']].rename(columns={'folio': 'Household ID', 'ent': 'State'})

    return result