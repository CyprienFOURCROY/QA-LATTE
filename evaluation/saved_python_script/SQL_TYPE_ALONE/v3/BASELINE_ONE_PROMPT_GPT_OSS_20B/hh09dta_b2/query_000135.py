import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Filter households with "Last 12 months money owed credit/loans" = Value (crh02_1 == 1)
    crh_filtered = df_crh[df_crh["crh02_1"] == 1][["folio"]]
    
    # Filter households with "Last 5 years HH: disease/accident/hospital HHM?" = Yes (se01b == 1)
    se_filtered = df_se[df_se["se01b"] == 1][["folio"]]
    
    # Intersection of folios satisfying both conditions
    common_folios = pd.merge(crh_filtered, se_filtered, on="folio", how="inner")
    
    # Merge with portad to get age
    merged = pd.merge(common_folios, df_portad, on="folio", how="inner")
    
    avg_age = merged["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})