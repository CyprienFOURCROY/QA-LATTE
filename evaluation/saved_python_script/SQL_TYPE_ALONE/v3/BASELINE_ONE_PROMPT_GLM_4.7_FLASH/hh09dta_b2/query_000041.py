import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter ii_ah for HHM owns motor vehicle? (1: Yes)
    mask_ah = df_ah['ah03d'] == 1
    folios_with_vehicle = df_ah.loc[mask_ah, 'folio'].unique()

    # Filter ii_crh for Last 12 months money owed credit/loans (1: Value)
    mask_crh = df_crh['crh02_1'] == 1
    folios_with_debt = df_crh.loc[mask_crh, 'folio'].unique()

    # Find the intersection of folios
    valid_folios = set(folios_with_vehicle).intersection(folios_with_debt)

    # Filter ii_portad based on valid folios
    df_filtered = df_portad[df_portad['folio'].isin(valid_folios)]

    # Group by State (ent) and calculate average age
    avg_age_by_state = df_filtered.groupby('ent')['edad'].mean()

    # Filter for average age > 30
    avg_age_by_state = avg_age_by_state[avg_age_by_state > 30]

    # Return as DataFrame
    return pd.DataFrame({"average_age": avg_age_by_state})