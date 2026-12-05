import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Filter households in Oaxaca (ent == 20)
    df = df_portad[df_portad["ent"] == 20][["folio", "edad"]]
    
    # Join with HHM ownership of living house
    df = df.merge(df_ah[["folio", "ah03a"]], on="folio", how="inner")
    df = df[df["ah03a"] == 1]
    
    # Join with credit/loan status
    df = df.merge(df_crh[["folio", "crh02_1"]], on="folio", how="inner")
    df = df[df["crh02_1"] == 2]
    
    # Compute average age
    avg_age = df["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})