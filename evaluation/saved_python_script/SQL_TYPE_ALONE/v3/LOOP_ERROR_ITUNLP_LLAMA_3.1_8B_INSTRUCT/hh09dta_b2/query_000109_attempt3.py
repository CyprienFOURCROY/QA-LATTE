import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_portad_filtered = df_portad[df_portad["ls"].isin(df_ah["ls"]) & df_portad["ah03a"] == 1]

    # Merge the filtered households with the ii_crh and ii_ah tables
    df_merged = pd.merge(df_portad_filtered, df_crh, on="folio")
    df_merged = pd.merge(df_merged, df_ah, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()

    return df_grouped