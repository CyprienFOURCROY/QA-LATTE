import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter out missing values for "Amount received directly Other Government Program"
    df_in["in02a10_2"] = df_in["in02a10_2"].fillna(0)

    # Group by "State" and calculate the average of "Amount received directly Other Government Program"
    avg_program = df_in.groupby("folio")["in02a10_2"].mean().reset_index()

    # Merge with "State" values from "ii_portad"
    avg_program = pd.merge(avg_program, df_portad[["folio", "ent"]], on="folio")

    # Group by "State" and calculate the average of "Amount received directly Other Government Program"
    avg_program = avg_program.groupby("ent")["in02a10_2"].mean().reset_index()

    # Sort by average in descending order and select the top 5
    avg_program = avg_program.sort_values(by="in02a10_2", ascending=False).head(5)

    # Rename columns
    avg_program = avg_program.rename(columns={"ent": "State", "in02a10_2": "Average"})

    # Add the number of households
    avg_program["Count"] = avg_program["State"].value_counts().reindex(avg_program["State"]).fillna(0)

    return avg_program