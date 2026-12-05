import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]["folio"].unique()

    # Filter households that feel unsafe at home
    unsafe_households = df_vlh[df_vlh["vlh04"].isin([3, 4])]["folio"].unique()

    # Filter households that own their living house
    own_households = df_ah[df_ah["ah03a"] == 1]["folio"].unique()

    # Find households that meet all criteria
    target_households = set(oaxaca_households) & set(unsafe_households) & set(own_households)

    # Get the value of living houses for these households
    target_df = df_ah[df_ah["folio"].isin(target_households) & (df_ah["ah04a_1"] == 1)]

    # Calculate the average value of living houses
    avg_value = target_df["ah04a_2"].mean()

    # Filter households with value greater than the average
    result_df = target_df[target_df["ah04a_2"] > avg_value][["folio", "ls", "ah04a_2"]]
    
    return result_df