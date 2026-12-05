import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]

    # Calculate average age
    avg_age = df_portad["edad"].mean()

    # Filter households based on criteria
    # 1. Age > average age
    # 2. Parcels/Owned Land (su021) is "Yes" (1)
    # 3. Last 5 years HH: dead HHM (se01a) is "Yes" (1)
    # 4. Last 12 months amount received pension? (in01e_1) is "Value in pesos" (1)
    
    mask = (
        (df_portad["edad"] > avg_age) &
        (df_su["su021"] == 1) &
        (df_se["se01a"] == 1) &
        (df_in["in01e_1"] == 1)
    )
    
    df_filtered = df_portad[mask].merge(df_vlh[mask], on="folio")
    df_filtered = df_filtered.merge(df_su[mask], on="folio")
    df_filtered = df_filtered.merge(df_se[mask], on="folio")
    df_filtered = df_filtered.merge(df_in[mask], on="folio")

    # Filter for "Do you know family/friend who has been kidnapped house/business in the last 5 years?" (vlh08c)
    # Exclude missing values
    df_kidnapped = df_filtered[df_filtered["vlh08c"].notna()]

    # Count occurrences of each value
    counts = df_kidnapped["vlh08c"].value_counts().sort_index()

    # Reset index to make values the column name
    result = counts.reset_index()
    result.columns = ["Do you know family/friend who has been kidnapped house/business in the last 5 years?", "number_of_households"]

    return result