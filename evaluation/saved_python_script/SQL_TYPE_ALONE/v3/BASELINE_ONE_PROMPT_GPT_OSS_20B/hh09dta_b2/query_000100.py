import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]
    
    # Households where HHM owns electronic device (ah03e == 1)
    df_ah_yes = df_ah[df_ah["ah03e"] == 1][["folio"]].drop_duplicates()
    
    # First age per household
    df_age = df_portad.groupby("folio", as_index=False)["edad"].first()
    
    # Merge to keep only households with electronic device
    df_filtered = pd.merge(df_age, df_ah_yes, on="folio", how="inner")
    
    # Compute average age over all households
    avg_age = df_age["edad"].mean()
    
    # Keep households with age greater than average
    df_filtered = df_filtered[df_filtered["edad"] > avg_age]
    
    # Merge with vlh to get 'vlh04'
    df_result = pd.merge(df_filtered, df_vlh[["folio", "vlh04"]], on="folio", how="left")
    
    # Sort by age descending and take top 9
    df_result = df_result.sort_values("edad", ascending=False).head(9)
    
    # Select required columns
    return df_result[["folio", "edad", "vlh04"]]