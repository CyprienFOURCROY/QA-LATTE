import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households that produce/sell dairy food
    df_dairy = df_in[df_in["inr02a"] == 1]

    # Merge with portad and ah tables
    df_dairy = pd.merge(df_dairy, df_portad, on="folio")
    df_dairy = pd.merge(df_dairy, df_ah, on="folio")

    # Filter households with max value living house > 500000 and avg age > 35
    df_filtered = df_dairy[(df_dairy["ah04a_2"] > 500000) & (df_dairy["edad"] > 35)]

    # Group by state and calculate average age, max value living house, and count
    df_grouped = df_filtered.groupby("ent").agg({
        "edad": "mean",
        "ah04a_2": "max",
        "folio": "count"
    }).reset_index()

    # Filter states with at least 10 households
    df_final = df_grouped[df_grouped["folio"] >= 10]

    # Calculate average age and max value living house for each state
    df_final["average_age"] = df_final["edad"]
    df_final["max_value_living_house"] = df_final["ah04a_2"]

    # Return the top 5 states
    return df_final.nlargest(5, "average_age")