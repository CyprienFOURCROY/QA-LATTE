import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca (ent = 20) and with crh02_1 = 1 (Value)
    filtered = df_portad.merge(df_crh, on="folio", how="inner")
    filtered = filtered[(filtered["ent"] == 20.0) & (filtered["crh02_1"] == 1.0)]

    # Calculate average age
    avg_age = filtered["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})