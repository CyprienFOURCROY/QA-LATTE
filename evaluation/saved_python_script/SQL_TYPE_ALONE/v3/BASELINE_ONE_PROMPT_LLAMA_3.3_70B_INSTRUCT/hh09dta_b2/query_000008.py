import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households from Oaxaca
    df_portad_oaxaca = df_portad[df_portad['ent'] == 20]

    # Filter households that own a living house
    df_ah_house = df_ah[df_ah['ah03a'] == 1]

    # Filter households that did not incur debts in the last 12 months
    df_crh_no_debt = df_crh[df_crh['crh02_1'] == 2]

    # Merge the dataframes
    df_merged = pd.merge(df_portad_oaxaca, df_ah_house, on='folio')
    df_merged = pd.merge(df_merged, df_crh_no_debt, on='folio')

    # Calculate the average age
    avg_age = df_merged['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})