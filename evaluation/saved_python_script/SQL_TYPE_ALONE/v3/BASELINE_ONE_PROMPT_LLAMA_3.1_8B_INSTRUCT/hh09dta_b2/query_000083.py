import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_in_others_program = df_in[df_in["in02a10"] > 0]

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    df_se_unemployment = df_in_others_program[df_in_others_program["in02a7"] == 1]

    # Filter households whose "Value electronic device?" is "Yes"
    df_ah_electronic_device = df_se_unemployment[df_ah["ah04e_1"] == 1]

    # Calculate the average of the "Value electronic device" (ignoring missing values)
    avg_electronic_device = df_ah_electronic_device["ah04e_2"].dropna().mean()

    # Calculate the total number of these households
    total_households = len(df_ah_electronic_device)

    return pd.DataFrame(
        {"average_electronic_device": [avg_electronic_device], "total_households": [total_households]}
    )