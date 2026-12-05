import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    
    df = (
        df_portad.merge(df_in[["folio", "in03a"]], on="folio", how="inner")
        .merge(df_se[["folio", "se01d"]], on="folio", how="inner")
    )
    
    filtered = df[
        (df["ent"] == 20) &  # Oaxaca
        (df["in03a"] == 1) &  # Liconsa Milk? Yes
        (df["se01d"] == 3)    # Lost viv/neg natural disaster No
    ]
    
    avg_age = filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})