import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "HHM owns living house?" is "Yes"
    df_ah_yes_house = df_ah[df_ah["ah03a"] == 1]

    # Filter households whose "Last 12 months money owed credit/loans" is "Did not incur debts in the last 12 months"
    df_crh_no_debt = df_crh[df_crh["crh02_1"] == 2]

    # Merge the three filtered DataFrames
    df_merged = pd.merge(df_portad_oaxaca, df_ah_yes_house, on="folio")
    df_merged = pd.merge(df_merged, df_crh_no_debt, on="folio")

    # Compute the average "Age Interviewed"
    avg_age = df_merged["edad"].mean()

    # Return the average age as a one-row DataFrame
    return pd.DataFrame({"average_age": [avg_age]})