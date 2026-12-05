import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    crh_value = df_crh[df_crh["crh02_1"] == 1]

    # Merge with portad to get the number of interviewed persons per household
    merged_df = pd.merge(crh_value, df_portad, on="folio")

    # Group by household and count the number of interviewed persons
    grouped = merged_df.groupby("folio").size().reset_index(name="count")

    # Get the maximum count
    max_count = grouped["count"].max()

    return pd.DataFrame({"max_interviewed_persons": [max_count]})