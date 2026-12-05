import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # Merge the tables on "folio"
    merged_df = df_portad.merge(df_in, on="folio")
    merged_df = merged_df.merge(df_crh, on="folio")
    merged_df = merged_df.merge(df_se, on="folio")

    # Filter households whose "State" is "Oaxaca" and whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = merged_df[(merged_df["ent"] == 20) & (merged_df["se01d"] == 1) & (merged_df["crh02_1"] == 1)]

    # Compute the average "Last 12 months money value in pesos owed credit/loans" (computed over all these households; ignoring missing values)
    average_value = filtered_df["crh02_2"].dropna().mean()

    # Compute the total number of these households
    total_households = filtered_df.shape[0]

    # Return a pandas DataFrame with the average value and the total number of households
    return pd.DataFrame(
        {"average_value": [average_value], "total_households": [total_households]}
    )