import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households based on conditions
    filtered_df = (
        df_portad
        .merge(df_in, on="folio")
        .merge(df_crh, on="folio")
        .query("edad > 18")
        .query("in02a10 > 0")
        .query("crh02_1 == 1")
        .query("crh01_1a == 1")
    )

    # Calculate the average debt value
    avg_debt_value = (
        df_crh
        .query("crh02_1 == 1")
        [["crh02_2"]]
        .dropna()
        .mean()
        .iloc[0]
    )

    # Further filter based on average debt value
    final_filtered_df = filtered_df.query("crh02_2 > @avg_debt_value")

    # Count the number of households and the total number of interviewed persons
    num_households = len(final_filtered_df)
    total_interviewed_persons = len(final_filtered_df)

    return pd.DataFrame(
        {
            "num_households": [num_households],
            "total_interviewed_persons": [total_interviewed_persons]
        }
    )