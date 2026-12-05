import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    # Compute average age of households with lost viv/neg natural disaster = Yes (se01d == 1)
    eligible_folios = df_se.loc[df_se["se01d"] == 1, "folio"]
    avg_age = df_portad.loc[df_portad["folio"].isin(eligible_folios), "edad"].mean()
    # Filter households in Oaxaca (ent == 20) with age greater than the average
    filtered = df_portad[(df_portad["ent"] == 20) & (df_portad["edad"] > avg_age)]
    # Return first 10 in original order with required columns
    return filtered[["folio", "ls", "edad", "ent"]].head(10)