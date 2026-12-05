import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_in[df_in["crh02_1"] == 1]

    # Group by "State" and calculate the maximum of "Last 12 months money value in pesos owed credit/loans" across households
    max_values = filtered_df.groupby("ent")["crh02_2"].max()

    # Get the 5 values of "State" with the highest maximum
    top_5_states = max_values.nlargest(5).index

    # For each of these states, get the maximum value of "Last 12 months money value in pesos owed credit/loans"
    max_values = max_values.loc[top_5_states]

    # Create a DataFrame with the results
    result_df = pd.DataFrame({"State": top_5_states, "Maximum": max_values})

    return result_df