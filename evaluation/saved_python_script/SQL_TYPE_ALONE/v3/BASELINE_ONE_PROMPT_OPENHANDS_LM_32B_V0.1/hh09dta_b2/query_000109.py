import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households that own a living house
    households_with_living_house = df_ah[df_ah["ah03a"] == 1]["folio"].unique()

    # Filter portad data for these households
    filtered_portad = df_portad[df_portad["folio"].isin(households_with_living_house)]

    # Group by state and calculate the average age
    result = filtered_portad.groupby("ent")["edad"].mean().reset_index()
    
    return result.rename(columns={"ent": "state", "edad": "average_age"})