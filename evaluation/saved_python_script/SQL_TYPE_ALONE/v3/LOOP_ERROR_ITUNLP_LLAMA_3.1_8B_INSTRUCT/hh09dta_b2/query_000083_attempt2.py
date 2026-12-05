import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Oaxaca"
    df_portad_oaxaca = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_in_others_program = df_in[df_in["in02a10_1"] == 1]

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    df_ah_unemployment = df_ah[df_ah["se01c"] == 1]

    # Filter households whose "Value electronic device?" is "Yes"
    df_ah_electronic_device = df_ah[df_ah["ah04e_1"] == 1]

    # Merge the filtered tables
    df_merge = pd.merge(df_portad_oaxaca, df_in_others_program, on="folio")
    df_merge = pd.merge(df_merge, df_ah_unemployment, on="folio")
    df_merge = pd.merge(df_merge, df_ah_electronic_device, on="folio")

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_merge = df_merge[df_merge["in02a10_2"] > 0]

    # Calculate the average of the "Value electronic device" (ignoring missing values)
    avg_electronic_device = df_merge["ah04e_2"].dropna().mean()

    # Calculate the total number of these households
    total_households = df_merge.shape[0]

    # Return the result as a one-row DataFrame
    return pd.DataFrame(
        {"average_electronic_device": [avg_electronic_device], "total_households": [total_households]}
    )