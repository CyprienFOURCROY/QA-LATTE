import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "HHM owns electronic device?" is "Yes"
    filtered_df = df_in[df_in["ah03e"] == 1]

    # Group by "State" and calculate the average "Age Interviewed" for each group
    avg_age_by_state = filtered_df.groupby("ent")["edad"].mean().reset_index()

    return avg_age_by_state