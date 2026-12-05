import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]
    
    # Average Value living house for households that own a motor car
    avg_val_living_house = df_ah.loc[df_ah["ah04d1_1"] == 1, "ah04a_2"].mean()
    
    # Filter households that own a living house and have Value living house > average
    filtered_ah = df_ah[
        (df_ah["ah03a"] == 1) &
        (df_ah["ah04a_2"] > avg_val_living_house)
    ]
    
    # Merge with portad to get age
    merged = filtered_ah.merge(df_portad[["folio", "edad"]], on="folio", how="inner")
    
    # Select top 9 by age
    result = merged[["folio", "edad"]].sort_values(by="edad", ascending=False).head(9).reset_index(drop=True)
    
    return result