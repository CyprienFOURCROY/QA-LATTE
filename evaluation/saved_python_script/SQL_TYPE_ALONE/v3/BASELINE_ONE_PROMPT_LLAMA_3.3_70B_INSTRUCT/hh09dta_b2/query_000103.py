import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns motor vehicle?" is "Yes" and "HHM owns/shares non-ag business" is "Yes"
    df_ah_filtered = df_ah[df_ah['ah03d'] == 1]
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_ah_filtered, df_nna_filtered, on='folio')

    # Merge the merged dataframe with 'ii_portad' on 'folio'
    df_merged = pd.merge(df_merged, df_portad, on='folio')

    # Group by 'ent' (State) and calculate the average of 'nna02' (ignoring missing values) and the number of households
    result = df_merged.groupby('ent')['nna02'].agg(['mean', 'count']).reset_index()

    # Rename the columns
    result = result.rename(columns={'ent': 'State', 'mean': 'average_nna02', 'count': 'number_of_households'})

    return result