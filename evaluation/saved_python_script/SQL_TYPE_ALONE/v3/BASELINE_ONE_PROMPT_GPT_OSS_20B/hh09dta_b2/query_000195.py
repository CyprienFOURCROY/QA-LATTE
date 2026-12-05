import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Compute average age over all households
    avg_age = df_portad["edad"].mean()
    
    # Filter households where last 5 years HH: lost viv/neg natural disaster is Yes (se02da_1 == 1)
    df_se_yes = df_se[df_se["se02da_1"] == 1]
    
    # Filter households where HHM owns motor vehicle (ah03d == 1) and individual ID is 1 (HHM)
    df_ah_yes = df_ah[(df_ah["ah03d"] == 1) & (df_ah["ls"] == 1)]
    
    # Merge the three dataframes on 'folio'
    df_merged = df_oaxaca.merge(df_se_yes, on="folio", how="inner")
    df_merged = df_merged.merge(df_ah_yes, on="folio", how="inner")
    
    # Filter households with age greater than average age
    df_filtered = df_merged[df_merged["edad"] > avg_age]
    
    # Count distinct households
    count = df_filtered["folio"].nunique()
    
    return pd.DataFrame({"count": [count]})