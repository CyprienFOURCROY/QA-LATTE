import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca"
    df_filtered = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_filtered = df_filtered[df_filtered["se01d"] == 1]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_filtered[df_filtered["crh02_1"] == 1]

    # Merge the filtered households with the ii_in table
    df_merged = pd.merge(df_filtered, df_in, on="folio")

    # Compute the average "Last 12 months money value in pesos owed credit/loans"
    avg_value = df_merged["crh02_2"].mean()

    # Count the total number of households
    total_households = len(df_merged)

    return pd.DataFrame(
        {"average_value": [avg_value], "total_households": [total_households]}
    )