import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_se, on="folio", how="inner").merge(df_vlh, on="folio", how="inner")
    
    # Overall average age across all households
    overall_avg_age = df_portad["edad"].mean()
    
    # Filter conditions
    filtered = df[
        (df["se01d"] == 1) &          # Last 5 years HH: lost viv/neg natural disaster is Yes
        (df["vlh12a"] == 1) &         # Entered force rob in HH: Yes, into the dwelling you currently live in
        (df["ent"] == 20) &           # State is Oaxaca
        (df["edad"] > overall_avg_age)  # Age Interviewed greater than overall average
    ]
    
    # Compute average age for the filtered subset
    avg_age = filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})