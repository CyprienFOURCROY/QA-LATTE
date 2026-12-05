import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]

    # Merge the filtered households with the ii_in table
    df_merged = pd.merge(df_filtered, df_in, on="folio")

    # Compute the average "Value money paid in pesos last 12 months" (ignoring missing values)
    avg_value = df_merged["crh03_2"].dropna().mean()

    return pd.DataFrame({"average_value": [avg_value]})