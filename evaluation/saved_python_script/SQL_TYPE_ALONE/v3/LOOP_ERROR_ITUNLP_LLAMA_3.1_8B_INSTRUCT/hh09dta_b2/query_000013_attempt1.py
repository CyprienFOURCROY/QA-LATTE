import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "State" is "Oaxaca" and whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = df_portad[(df_portad["ent"] == 20) & (df_portad["se01d"] == 1)]

    # Compute the average "Age Interviewed" over these households
    avg_age = filtered_df["edad"].mean()

    # Filter households whose "Age Interviewed" is greater than the average "Age Interviewed"
    filtered_df = filtered_df[filtered_df["edad"] > avg_age]

    # Select the required columns
    result_df = filtered_df[["folio", "edad", "se01d", "nna01"]]

    return result_df