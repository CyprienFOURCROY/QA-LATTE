import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_value = df_crh[df_crh['crh02_1'] == 1.0]

    # Filter households whose "Last 12 months received Liconsa Milk?" is "No"
    df_in_no_milk = df_in[df_in['in03a'] == 3.0]

    # Merge the DataFrames
    df_merged = pd.merge(df_portad_oaxaca, df_crh_value, on='folio')
    df_merged = pd.merge(df_merged, df_in_no_milk, on='folio')

    # Sort the merged DataFrame by "Age Interviewed" and select the 5 households with the lowest "Age Interviewed"
    df_lowest_age = df_merged.sort_values(by='edad').head(5)

    # Select the "Household ID" and "Age Interviewed" columns
    df_result = df_lowest_age[['folio', 'edad']]

    return df_result