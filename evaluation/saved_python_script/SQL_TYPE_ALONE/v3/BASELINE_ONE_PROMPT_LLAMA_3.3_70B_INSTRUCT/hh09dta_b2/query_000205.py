import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter the data for households in Oaxaca
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Filter the data for households with "Last 12 months money owed credit/loans" as "Value"
    df_crh_value = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge the two dataframes on the 'folio' column
    df_merged = pd.merge(df_portad_oaxaca, df_crh_value, on='folio')

    # Calculate the average "Age Interviewed"
    avg_age = df_merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})