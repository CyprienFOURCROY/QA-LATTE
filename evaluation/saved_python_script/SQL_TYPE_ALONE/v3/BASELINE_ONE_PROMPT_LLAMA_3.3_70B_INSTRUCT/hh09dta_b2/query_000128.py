import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_in_filtered = df_in[df_in['inr02a'] == 1.0]

    # Filter households whose "State" is "Oaxaca"
    df_portad_filtered = df_portad[df_portad['ent'] == 20.0]

    # Merge the filtered dataframes
    df_merged = pd.merge(df_in_filtered, df_portad_filtered, on='folio')

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    df_su_filtered = df_su[df_su['su01'] == 1.0]

    # Merge the filtered dataframes
    df_merged = pd.merge(df_merged, df_su_filtered, on='folio')

    # Group by "State" and count the number of households
    df_grouped = df_merged.groupby('ent').size().reset_index(name='count')

    # Filter households with a recorded "Expense in chemical fertilizer"
    df_merged_filtered = df_merged[df_merged['su231'].notna()]

    # Group by "State" and count the number of households with a recorded "Expense in chemical fertilizer"
    df_grouped_filtered = df_merged_filtered.groupby('ent').size().reset_index(name='count_with_fertilizer')

    # Merge the two dataframes
    df_result = pd.merge(df_grouped, df_grouped_filtered, on='ent', how='left')

    # Fill NaN values with 0
    df_result['count_with_fertilizer'] = df_result['count_with_fertilizer'].fillna(0).astype(int)

    return df_result