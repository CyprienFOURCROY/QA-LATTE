import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns electronic device?" is "Yes"
    filtered_df = df_ah[df_ah["ah03e"] == 1]

    # Merge with ii_portad to get the "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    avg_age_by_state = merged_df.groupby("ent")["edad"].mean().reset_index()

    return avg_age_by_state