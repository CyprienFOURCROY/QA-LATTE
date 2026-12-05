import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_portad.merge(df_crh, on="folio")
    filtered_df = filtered_df[(filtered_df["ent"] == 20) & (filtered_df["crh02_1"] == 1)]

    # Compute the average "Age Interviewed"
    avg_age = filtered_df["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})