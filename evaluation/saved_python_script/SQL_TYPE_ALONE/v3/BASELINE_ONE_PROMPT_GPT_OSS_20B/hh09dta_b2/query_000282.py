import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge on household and individual IDs
    df = pd.merge(df_portad, df_ah, on=["folio", "ls"], how="inner")
    # Filter households in Oaxaca (state code 20)
    df_oaxaca = df[df["ent"] == 20]
    # Compute average age over all Oaxaca households
    avg_age = df_oaxaca["edad"].mean()
    # Filter households with motor vehicle yes and age less than average
    result = df_oaxaca[(df_oaxaca["ah03d"] == 1) & (df_oaxaca["edad"] < avg_age)]
    # Select required columns
    return result[["folio", "ls", "edad", "ent"]].reset_index(drop=True)