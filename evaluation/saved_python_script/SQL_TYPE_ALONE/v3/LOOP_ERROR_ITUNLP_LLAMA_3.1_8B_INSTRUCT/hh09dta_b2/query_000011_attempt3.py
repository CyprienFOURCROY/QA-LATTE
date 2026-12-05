import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_dairy = df_in[df_in["inr02a"] == 1]

    # Merge with ii_portad to get Age Interviewed
    df_dairy = pd.merge(df_dairy, df_portad, on="folio")

    # Filter households whose "Value living house" is greater than 500000 (ignoring missing values)
    df_living_house = df_dairy[df_dairy["ah04a_2"].notna() & (df_dairy["ah04a_2"] > 500000)]

    # Filter households whose "State" is in [2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 28, 29, 30, 31, 32]
    df_state = df_living_house[df_living_house["ent"].isin([2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 28, 29, 30, 31, 32])]

    # Group by "State" and calculate average "Age Interviewed" and count
    df_avg_age = df_state.groupby("ent")["edad"].mean().reset_index()

    # Filter households whose average "Age Interviewed" is greater than 35
    df_avg_age = df_avg_age[df_avg_age["edad"] > 35]

    # Filter households with at least 10 households
    df_avg_age = df_avg_age[df_avg_age["edad"].count() >= 10]

    # Merge with ii_ah to get maximum "Value living house"
    df_avg_age = pd.merge(df_avg_age, df_ah[["folio", "ah04a_2"]], on="folio")

    # Group by "State" and calculate maximum "Value living house" and count
    df_max_living_house = df_avg_age.groupby("ent")["ah04a_2"].max().reset_index()

    # Merge with df_avg_age to get average "Age Interviewed" and count
    df_max_living_house = pd.merge(df_max_living_house, df_avg_age[["ent", "edad", "edad"]], on="ent")

    # Group by "State" and calculate average "Age Interviewed", maximum "Value living house", and count
    df_result = df_max_living_house.groupby("ent")[["edad", "ah04a_2", "edad"]].mean().reset_index()

    # Rename columns
    df_result = df_result.rename(columns={"edad": "average_age", "ah04a_2": "max_living_house", "edad": "count"})

    return df_result