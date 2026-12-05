import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3.0, 4.0])]['folio'].unique()

    # Filter households where "Last 5 years HH: dead HHM" is "Yes"
    dead_hhm_households = df_se[df_se['se01a'] == 1.0]['folio'].unique()

    # Find intersection of households meeting both conditions
    target_households = set(unsafe_households) & set(dead_hhm_households)

    # Get ages for these households from ii_portad
    result = df_portad[df_portad['folio'].isin(target_households)][['folio', 'edad']]

    # Calculate average age
    avg_age = result['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})