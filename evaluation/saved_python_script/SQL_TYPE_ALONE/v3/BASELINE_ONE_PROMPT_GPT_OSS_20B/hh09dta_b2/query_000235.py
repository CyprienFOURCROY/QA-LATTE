import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]
    
    # Households where Value electronic device? is Yes
    households_electronic = set(df_ah.loc[df_ah["ah04e_1"] == 1, "folio"])
    
    # Households where HHM owns/shares non-ag business is Yes
    households_nna = set(df_nna.loc[df_nna["nna01"] == 1, "folio"])
    
    # Households where Total times entered rob house/business/parcel since 2005 > 0
    households_vlh = set(df_vlh.loc[df_vlh["vlh18a"] > 0, "folio"])
    
    # Intersection of all conditions
    households_common = households_electronic & households_nna & households_vlh
    
    if not households_common:
        avg_value = 0.0
    else:
        # Filter ah rows for these households
        df_ah_filtered = df_ah.loc[df_ah["folio"].isin(households_common)]
        # Sum Value electronic device per household, treating NaN as 0
        total_per_household = df_ah_filtered.groupby("folio")["ah04e_2"].sum()
        # Compute average over households
        avg_value = total_per_household.mean()
    
    return pd.DataFrame({"average_value_electronic_device": [avg_value]})