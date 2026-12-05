import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # se01d = 1 means "Yes"
    households_lost_viv = df_se[df_se['se01d'] == 1.0]['folio'].unique()

    # Merge with portad to get state information
    df_portad_filtered = df_portad[df_portad['folio'].isin(households_lost_viv)]

    # Merge with crh to get total debts + interests
    df_merged = pd.merge(df_portad_filtered, df_crh, on='folio', how='inner')

    # Calculate average of "Value pesos total debts + interests" (crh04_2) by state
    # Only consider non-missing values
    result = df_merged[df_merged['crh04_2'].notna()].groupby('ent')['crh04_2'].mean().reset_index()

    # Sort by average in descending order and take top 10
    result = result.sort_values('crh04_2', ascending=False).head(10)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Total_Debts_Interests']

    return result