import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    
    # Calculate average age
    avg_age = df_portad["edad"].mean()
    
    # Filter households where "HHM owns electronic device?" (ah03e) is "Yes" (1)
    # and Age Interviewed (edad) is greater than the average age.
    # We join on 'folio' to get the household-level data.
    # Note: The question asks for "households", implying we look at the household record.
    # The 'edad' column is in the individual table (ii_portad), but the condition is on the household's average or representative age?
    # The prompt says "whose 'Age Interviewed' is greater than the average 'Age Interviewed' over all households".
    # Since 'edad' is per individual, and we are selecting households, we likely need to filter individuals first,
    # then group by household to find the household with the highest age among those meeting the criteria?
    # OR, does "Age Interviewed" refer to the specific individual's age in the context of the household record?
    # Given the phrasing "Which 9 households... have the highest 'Age Interviewed' of households", it implies aggregating age per household.
    # However, the sample data shows 'edad' as a float per row (individual).
    # Let's assume we filter individuals where ah03e==1 and edad > avg_age, then group by folio to find the max age per household,
    # and then select the top 9 households by that max age.
    
    # Step 1: Merge individual data with asset data
    # We need to join ii_portad (has edad, folio) with ii_ah (has ah03e, folio)
    merged = df_portad.merge(df_ah, on="folio", how="inner")
    
    # Step 2: Filter for electronic device owners (ah03e == 1) and age > average
    # Note: ah03e is 1 for Yes, 3 for No.
    filtered = merged[(merged["ah03e"] == 1) & (merged["edad"] > avg_age)]
    
    if filtered.empty:
        return pd.DataFrame(columns=["Household ID", "Age Interviewed", "Feel safe at home?"])
    
    # Step 3: Group by household (folio) and find the maximum age for each household
    # This interprets "highest 'Age Interviewed' of households" as the max age found within that household among the filtered individuals.
    household_max_age = filtered.groupby("folio")["edad"].max().reset_index()
    household_max_age.columns = ["Household ID", "Age Interviewed"]
    
    # Step 4: Sort by Age Interviewed descending and take top 9
    top_9 = household_max_age.sort_values("Age Interviewed", ascending=False).head(9)
    
    # Step 5: Join with df_vlh to get "Feel safe at home?" (vlh04)
    # vlh04 values: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe.
    result = top_9.merge(df_vlh, on="Household ID", how="left")
    
    # Select required columns
    result = result[["Household ID", "Age Interviewed", "vlh04"]]
    result.columns = ["Household ID", "Age Interviewed", "Feel safe at home?"]
    
    return result