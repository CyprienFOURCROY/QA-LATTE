import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad["ent"] == 20]
    
    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than 0
    households_with_crime = df_vlh[df_vlh["vlh18a"] > 0]
    
    # Compute the average "Total times entered rob house/business/parcel since 2005" for these households
    avg_crime = households_with_crime["vlh18a"].mean()
    
    # Filter households whose "Total times entered rob house/business/parcel since 2005" is greater than the average
    households_with_high_crime = df_vlh[df_vlh["vlh18a"] > avg_crime]
    
    # Merge the two filters
    high_crime_oaxaca_households = pd.merge(oaxaca_households, households_with_high_crime, on="folio")
    
    # Select the desired columns
    result = high_crime_oaxaca_households[["folio", "vlh18a", "ent"]]
    
    # Return the first 10 rows
    return result.head(10)