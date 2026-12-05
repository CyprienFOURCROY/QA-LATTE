import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Calculate average age across all households
    avg_age = df_portad['edad'].mean()

    # Filter households where age > average age and nna01 == 1 (Yes)
    filtered = df_portad[
        (df_portad['edad'] > avg_age) &
        (df_portad['folio'].isin(df_nna[df_nna['nna01'] == 1.0]['folio']))
    ]

    # Get the nna02 values for these households
    result = df_nna[
        df_nna['folio'].isin(filtered['folio']) &
        df_nna['nna02'].notna()
    ]

    # Calculate the average
    avg_nna02 = result['nna02'].mean()

    return pd.DataFrame({"average_nna02": [avg_nna02]})