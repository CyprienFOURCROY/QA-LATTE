import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households in Oaxaca (ent = 20) with non-ag business = No
    oaxaca_no_business = df_portad.merge(df_nna, on='folio')
    oaxaca_no_business = oaxaca_no_business[
        (oaxaca_no_business['ent'] == 20.0) &
        (oaxaca_no_business['nna01'] == 2.0)
    ]

    # Calculate average age for these households
    avg_age = oaxaca_no_business['edad'].mean()

    # Filter households in Oaxaca with non-ag business = Yes and age > avg_age
    result = df_portad.merge(df_nna, on='folio')
    result = result[
        (result['ent'] == 20.0) &
        (result['nna01'] == 1.0) &
        (result['edad'] > avg_age)
    ]

    # Select required columns
    result = result[['folio', 'edad', 'nna01']]
    result.columns = ['Household ID', 'Age Interviewed', 'HHM owns/shares non-ag business']

    return result