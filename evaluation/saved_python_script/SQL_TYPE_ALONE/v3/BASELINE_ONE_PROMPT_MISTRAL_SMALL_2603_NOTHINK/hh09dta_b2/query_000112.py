import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Calculate average age for households with Amount received directly Other Government Program > 0
    avg_age = df_portad[df_portad['folio'].isin(
        df_in[df_in['in02a10'] > 0]['folio']
    )]['edad'].mean()

    # Filter households in Oaxaca with age > average_age
    result = df_portad[
        (df_portad['ent'] == 20.0) &  # Oaxaca state code
        (df_portad['edad'] > avg_age)
    ][['folio', 'edad', 'ent']]

    # Rename columns to match expected output
    result = result.rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed', 'ent': 'State'})

    return result