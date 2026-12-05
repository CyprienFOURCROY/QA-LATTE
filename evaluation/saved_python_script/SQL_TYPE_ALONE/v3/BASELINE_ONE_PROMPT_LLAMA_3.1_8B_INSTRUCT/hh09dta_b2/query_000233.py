import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households whose "State" is "Oaxaca"
    df_filtered = df_portad[df_portad["ent"] == 20]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    df_filtered = df_filtered.merge(df_in, on="folio")
    df_filtered = df_filtered[df_filtered["in02a10"] > 0]

    # Filter households whose "Expense in workers" is greater than 0
    df_filtered = df_filtered.merge(df_su, on="folio")
    df_filtered = df_filtered[df_filtered["su237"] > 0]

    # Sort the households by "Age Interviewed" in descending order and select the top 5
    df_sorted = df_filtered.sort_values(by="edad", ascending=False).head(5)

    # Return the "Age Interviewed" values for the top 5 households
    return pd.DataFrame({"Age Interviewed": df_sorted["edad"]})