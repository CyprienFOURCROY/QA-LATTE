import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter conditions
    state_oaxaca = df_portad["ent"] == 20
    owns_living_house = df_ah["ah03a"] == 1
    no_debt = df_crh["crh02_1"] == 2

    # Merge tables on folio
    merged_df = df_portad.merge(df_ah, on="folio").merge(df_crh, on="folio")

    # Apply filters
    filtered_df = merged_df[state_oaxaca & owns_living_house & no_debt]

    # Calculate average age
    avg_age = filtered_df["edad"].mean()

    # Return result as a DataFrame
    return pd.DataFrame({"average_age": [avg_age]})