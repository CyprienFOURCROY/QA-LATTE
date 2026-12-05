import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Individual ID" is "01" and whose "HHM owns/shares non-ag business" is "Yes"
    df_filtered = pd.merge(df_portad[df_portad['ls'] == '01'], df_nna[df_nna['nna01'] == 1.0], on='folio')

    # Compute average "Age Interviewed" over the filtered households
    avg_age = df_filtered['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    df_result = df_filtered[df_filtered['edad'] > avg_age][['folio', 'ent']]

    return df_result