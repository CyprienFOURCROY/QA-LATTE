import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households for which the answer to "Feel safe at home?" is "Unsafe" or "Very unsafe"
    df_vlh_filtered = df_vlh[(df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_filtered = df_crh[df_crh['crh03_1'] == 1]

    # Merge the filtered dataframes
    df_merged = pd.merge(df_vlh_filtered, df_nna_filtered, on='folio')
    df_merged = pd.merge(df_merged, df_crh_filtered, on='folio')
    df_merged = pd.merge(df_merged, df_portad, on='folio')

    # Group by "State" and calculate the average of "Value money paid in pesos last 12 months"
    df_grouped = df_merged.groupby('ent')['crh03_2'].mean().reset_index()

    # Get the top 5 states with the highest average
    df_top_5 = df_grouped.nlargest(5, 'crh03_2')

    return df_top_5