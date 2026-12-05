import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter by State "Oaxaca" (20)
    df_portad_filtered = df_portad[df_portad["ent"] == 20]

    # Filter by Amount received directly Other Government Program greater than 0
    df_in_filtered = df_in[df_in["in02a10"] > 0]

    # Filter by Which type of institution HHM have savings: Bank
    df_crh_filtered = df_crh[df_crh["crh01_1b"] == 2]

    # Filter by Last 12 months money owed credit/loans: Value
    df_crh_filtered = df_crh_filtered[df_crh_filtered["crh02_1"] == 1]

    # Merge the filtered DataFrames
    merged_df = pd.merge(df_portad_filtered, df_in_filtered, on="folio")
    merged_df = pd.merge(merged_df, df_crh_filtered, on="folio")

    # Calculate the average Age Interviewed
    avg_age = merged_df["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})