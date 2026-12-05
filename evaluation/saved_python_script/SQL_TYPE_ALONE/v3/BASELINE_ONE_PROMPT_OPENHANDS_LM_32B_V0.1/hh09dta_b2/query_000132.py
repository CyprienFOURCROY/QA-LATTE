import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Calculate the average age of households in Oaxaca
    avg_age_oaxaca = oaxaca_households["edad"].mean()
    
    # Merge portad and ah tables on folio
    merged_df = pd.merge(df_portad, df_ah, on="folio")
    
    # Filter households that own a motor vehicle and have age less than the average age in Oaxaca
    result = merged_df[(merged_df["ah03d"] == 1) & (merged_df["edad"] < avg_age_oaxaca)]
    
    return result