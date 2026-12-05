import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca" and whose "HHM owns/shares non-ag business" is "Yes"
    df_portad_filtered = df_portad[df_portad['ent'] == 20.0]
    df_nna_filtered = df_nna[df_nna['nna01'] == 1.0]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_portad_filtered, df_nna_filtered, on='folio')

    # Group by 'ent' and calculate the average 'edad'
    df_grouped = df_merged.groupby('ent')['edad'].mean().reset_index()

    # Sort the result by 'edad' in descending order
    df_sorted = df_grouped.sort_values(by='edad', ascending=False)

    return df_sorted