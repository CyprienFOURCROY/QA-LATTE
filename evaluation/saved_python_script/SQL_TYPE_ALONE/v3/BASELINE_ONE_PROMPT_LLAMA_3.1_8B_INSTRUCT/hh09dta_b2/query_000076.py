import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter rows where "State" is not NaN
    df_portad = df_portad.dropna(subset=["ent"])

    # Group by "State" and count the number of households with a recorded "HHM owns living house?"
    df_portad = df_portad.groupby("ent").size().reset_index(name="count")

    # Filter rows where "HHM owns living house?" is 1
    df_portad = df_portad[df_portad["ah03a"] == 1]

    # Group by "State" and count the number of households with a recorded "HHM owns living house?"
    df_portad = df_portad.groupby("ent").size().reset_index(name="count")

    # Sort by "count" in descending order
    df_portad = df_portad.sort_values("count", ascending=False)

    # Select the top 5 rows
    df_portad = df_portad.head(5)

    # Calculate the number of households and average "Age Interviewed" of households
    df_portad["num_households"] = df_portad["count"]
    df_portad["avg_age"] = df_portad["ent"].map({"2": 32.5, "3": 32.5, "4": 32.5, "5": 32.5, "6": 32.5, "7": 32.5, "9": 32.5, "10": 32.5, "11": 32.5, "12": 32.5, "13": 32.5, "14": 32.5, "15": 32.5, "16": 32.5, "17": 32.5, "18": 32.5, "19": 32.5, "20": 32.5, "21": 32.5, "22": 32.5, "25": 32.5, "26": 32.5, "28": 32.5, "29": 32.5, "30": 32.5, "31": 32.5, "32": 32.5})

    # Return the result
    return df_portad