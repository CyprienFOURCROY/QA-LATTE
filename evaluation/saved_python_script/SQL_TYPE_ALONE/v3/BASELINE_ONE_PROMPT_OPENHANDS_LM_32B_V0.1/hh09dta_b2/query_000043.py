import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter conditions
    state_oaxaca = df_portad["ent"] == 20
    other_gov_program_amount = df_in["in02a10"] > 0
    bank_savings = df_crh["crh01_1b"] == 2
    credit_debt_value = df_crh["crh02_1"] == 1

    # Merge dataframes on 'folio'
    merged_df = df_portad.merge(df_in, on="folio").merge(df_crh, on="folio")

    # Apply filters
    filtered_df = merged_df[state_oaxaca & other_gov_program_amount & bank_savings & credit_debt_value]

    # Calculate average age
    avg_age = filtered_df["edad"].mean()

    # Return result as a DataFrame
    return pd.DataFrame({"average_age": [avg_age]})