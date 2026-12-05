import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_inr_dairy = df_inr[df_inr['inr02a'] == 1.0]

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    df_se_unemployment = df_se[df_se['se01c'] == 1.0]

    # Merge the filtered dataframes
    df_merged = pd.merge(df_portad_oaxaca, df_inr_dairy, on='folio')
    df_merged = pd.merge(df_merged, df_se_unemployment, on='folio')

    # Calculate the average "Age Interviewed"
    avg_age = df_merged['edad'].mean()

    # Calculate the total number of these households
    total_households = len(df_merged)

    # Calculate the total number of these households with a recorded "Borrowed helped HH events"
    df_nna_borrowed = df_nna[df_nna['folio'].isin(df_merged['folio'])]
    df_se_borrowed = df_se[df_se['folio'].isin(df_merged['folio'])]
    total_borrowed = (df_se_borrowed['se05_1a'] == 1.0).sum()

    return pd.DataFrame({
        "average_age": [avg_age],
        "total_households": [total_households],
        "total_borrowed": [total_borrowed]
    })