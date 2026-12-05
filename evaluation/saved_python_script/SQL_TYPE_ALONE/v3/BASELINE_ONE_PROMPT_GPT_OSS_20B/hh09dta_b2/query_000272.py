import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge on household ID
    df = pd.merge(df_portad, df_ah, on="folio", how="inner")
    # Filter for Oaxaca (state code 20) and positive value living house
    df_oaxaca = df[(df["ent"] == 20) & (df["ah04a_2"] > 0)]
    # Compute average value living house
    avg_val = df_oaxaca["ah04a_2"].mean()
    # Select households with value > average
    result = df_oaxaca[df_oaxaca["ah04a_2"] > avg_val][["folio", "ah04a_2", "ent"]]
    result = result.rename(columns={"folio": "Household ID", "ah04a_2": "Value living house", "ent": "State"})
    return result.reset_index(drop=True)