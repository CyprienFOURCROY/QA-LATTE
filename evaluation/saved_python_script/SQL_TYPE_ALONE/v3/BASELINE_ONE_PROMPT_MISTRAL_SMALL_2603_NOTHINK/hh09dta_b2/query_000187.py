import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households with Individual ID "01" in Oaxaca
    oaxaca_mask = (df_portad['ent'] == 20.0) & (df_portad['ls'] == '01')
    oaxaca_ids = df_portad[oaxaca_mask]['folio'].unique()

    # Calculate average age for these households
    avg_age = df_portad[df_portad['folio'].isin(oaxaca_ids)]['edad'].mean()

    # Filter households with Individual ID "01", HHM owns non-ag business, and age > avg_age
    result_mask = (df_portad['ls'] == '01') & \
                  (df_nna['nna01'] == 1.0) & \
                  (df_portad['edad'] > avg_age)
    result_ids = df_portad[result_mask]['folio'].unique()

    # Merge with all tables to get all recorded information
    result = df_portad[df_portad['folio'].isin(result_ids)]
    result = result.merge(df_nna[df_nna['folio'].isin(result_ids)], on='folio', how='left')

    return result