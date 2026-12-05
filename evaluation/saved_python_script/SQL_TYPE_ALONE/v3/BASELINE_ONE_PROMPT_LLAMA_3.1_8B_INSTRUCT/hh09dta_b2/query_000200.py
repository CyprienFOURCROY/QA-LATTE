import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    df_lost_disaster = df_in[df_in["inr02d"] == 1]

    # Merge with ii_portad to get "Age Interviewed"
    df_lost_disaster = pd.merge(df_lost_disaster, df_portad, on="folio")

    # Calculate average "Age Interviewed" over all households
    avg_age_all = df_portad["edad"].mean()

    # Filter households whose average "Age Interviewed" is greater than the average "Age Interviewed" over all households
    df_lost_disaster = df_lost_disaster.groupby("ent")["edad"].mean().reset_index()
    df_lost_disaster = df_lost_disaster[df_lost_disaster["edad"] > avg_age_all]

    # Get the top 5 values of "State" with the highest average "Age Interviewed"
    top_states = df_lost_disaster.nlargest(5, "edad")[["ent", "edad"]].reset_index(drop=True)

    # Calculate the number of households for each state
    top_states["count"] = df_lost_disaster.groupby("ent").size()

    return top_states