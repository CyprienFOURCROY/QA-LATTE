import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_ah_yes_house = df_ah[df_ah["ah03a"] == 1]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_ah_yes_vehicle = df_ah_yes_house[df_ah_yes_house["ah03d"] == 1]

    # Compute the average "Age Interviewed" over these households
    avg_age = df_ah_yes_vehicle["edad"].mean()

    # Filter households for which the answer to "HHM owns living house?" is "Yes" and "Age Interviewed" is greater than the average
    df_portad_over_avg_age = df_portad[df_portad["edad"] > avg_age]

    # Merge the two tables on "folio" and "ls"
    df_merge = pd.merge(df_portad_over_avg_age, df_ah_yes_house, on=["folio", "ls"])

    # Filter the merged table to only include households for which the answer to "HHM owns living house?" is "Yes"
    df_merge = df_merge[df_merge["ah03a"] == 1]

    # Sort the table by "Age Interviewed" in descending order and select the top 10 rows
    df_top_10 = df_merge.sort_values(by="edad", ascending=False).head(10)

    # Return the top 10 rows
    return df_top_10[["edad"]]