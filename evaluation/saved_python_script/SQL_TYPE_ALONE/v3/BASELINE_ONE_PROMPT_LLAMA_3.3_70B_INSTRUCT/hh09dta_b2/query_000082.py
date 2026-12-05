import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "No"
    df_no_business = df_nna[df_nna['nna01'] == 2]

    # Merge with ii_portad to get "Age Interviewed"
    df_no_business = pd.merge(df_no_business, df_portad, on='folio')

    # Compute average "Age Interviewed" for households whose "HHM owns/shares non-ag business" is "No"
    avg_age_no_business = df_no_business['edad'].mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and "Age Interviewed" is greater than the average
    df_yes_business = df_nna[df_nna['nna01'] == 1]
    df_yes_business = pd.merge(df_yes_business, df_portad, on='folio')
    df_result = df_yes_business[(df_yes_business['edad'] > avg_age_no_business)]

    # Select required columns
    df_result = df_result[['folio', 'edad', 'nna01']]

    return df_result