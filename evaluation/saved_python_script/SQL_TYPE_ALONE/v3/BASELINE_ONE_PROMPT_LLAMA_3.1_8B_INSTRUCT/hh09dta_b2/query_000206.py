import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor car?" is "Yes"
    df_ah_motor_car = df_ah[df_ah["ah03d1_1"] == 1]

    # Filter households for which the answer to "Last 12 months received Pronjag?" is "Yes"
    df_in_pronjag = df_in[df_in["in03b"] == 1]

    # Get the values of "State" occurring among households for which the answer to "Last 12 months received Pronjag?" is "Yes"
    states_pronjag = df_in_pronjag["ent"].unique()

    # Filter households for which the answer to "HHM owns motor car?" is "Yes" and whose "State" appears among the values of "State" occurring among households for which the answer to "Last 12 months received Pronjag?" is "Yes"
    df_ah_motor_car_states = df_ah_motor_car[df_ah_motor_car["ent"].isin(states_pronjag)]

    # Filter households for which the answer to "Last 12 months received Pronjag?" is "Yes" with at least one household for which the answer to "Last 12 months received Pronjag?" is "Yes"
    df_in_pronjag_count = df_in_pronjag.groupby("ent").size().reset_index(name="count")
    df_in_pronjag_count = df_in_pronjag_count[df_in_pronjag_count["count"] > 0]
    states_pronjag_count = df_in_pronjag_count["ent"].unique()

    # Filter households for which the answer to "HHM owns motor car?" is "Yes" and whose "State" appears among the values of "State" occurring among households for which the answer to "Last 12 months received Pronjag?" is "Yes" with at least one household for which the answer to "Last 12 months received Pronjag?" is "Yes"
    df_ah_motor_car_states_count = df_ah_motor_car_states[df_ah_motor_car_states["ent"].isin(states_pronjag_count)]

    # Group by "State" and calculate the average "Age Interviewed"
    df_ah_motor_car_states_count_avg_age = df_ah_motor_car_states_count.groupby("ent")["edad"].mean().reset_index()

    # Get the top 3 values of "State" with the highest average "Age Interviewed"
    df_ah_motor_car_states_count_avg_age = df_ah_motor_car_states_count_avg_age.nlargest(3, "edad")

    return df_ah_motor_car_states_count_avg_age