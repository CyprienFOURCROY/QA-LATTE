import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3, 4])]['folio'].unique()

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    value_debt_households = df_crh[df_crh['crh02_1'] == 1]['folio'].unique()

    # Intersection of both conditions
    target_households = set(unsafe_households) & set(value_debt_households)

    # Merge with portad to get age and state
    merged = pd.merge(df_portad[df_portad['folio'].isin(target_households)],
                      df_vlh[df_vlh['folio'].isin(target_households)],
                      on='folio')

    # Group by state and calculate average age
    result = merged.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'Average_Age']

    # Sort by average age descending and take top 10
    result = result.sort_values('Average_Age', ascending=False).head(10)

    return result