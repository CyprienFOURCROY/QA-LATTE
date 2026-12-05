import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1.0]

    # Merge the two dataframes on "folio"
    df_merged = pd.merge(df_portad, df_nna_filtered, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    df_result = df_merged.groupby("ent")["edad"].mean().reset_index()

    # Rename the columns
    df_result = df_result.rename(columns={"ent": "State", "edad": "average_age"})

    return df_result