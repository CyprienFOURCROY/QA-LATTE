import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    portad = tables["ii_portad"]
    se = tables["ii_se"]
    nna = tables["ii_nna"]

    # Filter by State (20 = Oaxaca) and Disaster (1 = Yes)
    # Join portad and se on folio
    df = portad.merge(se, on="folio", how="inner")
    mask = (df["ent"] == 20) & (df["se01d"] == 1)
    df_filtered = df[mask]

    # Calculate average age
    avg_age = df_filtered["edad"].mean()

    # Filter by age > average
    df_final = df_filtered[df_filtered["edad"] > avg_age]

    # Select required columns and merge with nna table
    result = df_final[["folio", "edad", "se01d"]].merge(
        nna[["folio", "nna01"]], on="folio", how="left"
    )

    return result