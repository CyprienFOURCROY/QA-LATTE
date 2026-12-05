import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_in_filtered = df_in[df_in["in02a10_1"] == 1]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_in_filtered = df_in_filtered[df_in_filtered["crh02_1"] == 1]

    # Filter households whose "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    df_crh_filtered = df_crh[df_crh["crh01_1a"] == 1]

    # Merge the filtered dataframes
    df_merged = pd.merge(df_in_filtered, df_crh_filtered, on="folio")

    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    # of "Last 12 months money value in pesos owed credit/loans" (computed over all households whose "Last 12 months money owed credit/loans" is "Value")
    avg_crh02_2 = df_in_filtered[df_in_filtered["crh02_1"] == 1]["crh02_2"].mean()
    df_merged = df_merged[df_merged["crh02_2"] > avg_crh02_2]

    # Filter households whose "Age Interviewed" is greater than 18
    df_portad_filtered = df_portad[df_portad["edad"] > 18]
    df_merged = pd.merge(df_merged, df_portad_filtered, on="folio")

    # Count the number of households and the total number of interviewed persons
    num_households = len(df_merged)
    num_persons = df_merged.groupby("folio")["in02a10_1"].sum().sum()

    # Return the result as a one-row DataFrame
    return pd.DataFrame({"num_households": [num_households], "num_persons": [num_persons]})