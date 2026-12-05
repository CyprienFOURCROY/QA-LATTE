import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes"
    df_motor_vehicle = df_in[df_in["inr02k"] == 1]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and "State" is not missing
    df_motor_vehicle = df_motor_vehicle.dropna(subset=["inr02k"])

    # Group by "State" and calculate the average of "Expense in seeds" (missing values count as 0)
    df_avg_seeds = df_motor_vehicle.groupby("inr02k")["inr04d"].transform(lambda x: np.mean(x.fillna(0)))

    # Get the top 10 values of "State" with the highest average of "Expense in seeds"
    top_states = df_avg_seeds.nlargest(10).index

    # Get the average of "Expense in seeds" for each of the top 10 states
    avg_seeds = df_avg_seeds.nlargest(10).values

    # Create a DataFrame with the top 10 states and their average "Expense in seeds"
    result = pd.DataFrame({"State": top_states, "Average Expense in Seeds": avg_seeds})

    return result