import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households based on the given conditions
    filtered_households = (
        df_portad
        .merge(df_in, on="folio")
        .merge(df_ah, on=["folio", "ls"])
        .query("ent == 20 & in02a10 > 0 & se01c == 1 & ah03e == 1")
    )

    # Calculate the average value of electronic devices
    avg_value_electronic_device = filtered_households["ah04e_2"].mean()

    # Get the total number of these households
    total_households = len(filtered_households)

    # Create a result DataFrame
    result = pd.DataFrame({
        "average_value_electronic_device": [avg_value_electronic_device],
        "total_households": [total_households]
    })

    return result