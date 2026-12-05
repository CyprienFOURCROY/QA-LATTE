import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    # Average age for households with Liconsa Milk = Yes (value 1)
    df_yes = (
        df_in[df_in["in03a"] == 1]
        .merge(df_portad[["folio", "edad"]], on="folio", how="inner")
    )
    avg_age = df_yes["edad"].mean()
    # Households with Liconsa Milk = No (value 3) and age > avg_age
    df_no = (
        df_in[df_in["in03a"] == 3]
        .merge(df_portad[["folio", "ls", "edad"]], on="folio", how="inner")
    )
    result = df_no[df_no["edad"] > avg_age][["folio", "ls", "edad", "in03a"]]
    return result