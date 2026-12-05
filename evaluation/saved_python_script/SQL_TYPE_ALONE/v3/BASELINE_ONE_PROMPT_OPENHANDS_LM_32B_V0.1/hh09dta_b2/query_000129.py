import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns electronic device
    households_with_electronic = df_ah[df_ah["ah03e"] == 1]["folio"].unique()

    # Filter portad table for these households
    filtered_portad = df_portad[df_portad["folio"].isin(households_with_electronic)]

    # Group by state and calculate average age
    result = filtered_portad.groupby("ent")["edad"].mean().reset_index()
    result.columns = ["state", "average_age"]

    return result