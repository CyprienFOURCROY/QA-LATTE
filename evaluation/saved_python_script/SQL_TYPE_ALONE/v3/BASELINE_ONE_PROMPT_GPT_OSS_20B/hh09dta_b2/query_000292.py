import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    # Compute average age
    avg_age = df_oaxaca["edad"].mean()
    # Select households with age greater than average
    df_filtered = df_oaxaca[df_oaxaca["edad"] > avg_age]
    # Sort by age descending and take top 11
    df_result = df_filtered.sort_values(by="edad", ascending=False).head(11)
    return df_result