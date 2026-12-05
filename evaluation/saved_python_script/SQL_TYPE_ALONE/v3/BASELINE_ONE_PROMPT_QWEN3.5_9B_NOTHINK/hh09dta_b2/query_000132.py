import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }
    
    # Calculate average age for households in Oaxaca
    # We need to join portad and ah on folio to get the state and age for each household member
    # However, the question asks for "households" where "HHM owns motor vehicle?" is Yes.
    # The "HHM" (Head of Household/Male) status isn't explicitly defined in the schema, 
    # but typically in these datasets, we look at the household level attributes.
    # The column 'ah03d' in ii_ah corresponds to "HHM owns motor vehicle?".
    # The condition "HHM owns motor vehicle?" is "Yes" means ah03d == 1.
    
    # First, let's identify households in Oaxaca.
    # We assume 'ent' in ii_portad represents the state of the household/interview.
    # Since multiple individuals (ls) can exist per household (folio), we need to be careful.
    # The question asks for "households" where the condition is met.
    # Usually, if any member is the HHM or if the household attribute is set, it applies.
    # Given the schema, 'ah03d' is a column in ii_ah which has one row per individual (ls).
    # But the question phrasing "HHM owns..." suggests a specific role. 
    # Without an explicit 'is_hhm' flag, we might assume the question implies checking the value of 'ah03d' 
    # for the household. If multiple rows exist for a folio, we might need to aggregate or check if ANY is Yes.
    # However, looking at the sample, 'ah03d' seems to be consistent or specific to the individual.
    # Let's assume the question implies: Find households (folios) where the value of 'ah03d' is 1 (Yes).
    # And the "Age Interviewed" (edad) of the household (likely the head or the one interviewed) is less than the average.
    # Since 'edad' is in ii_portad, we can calculate the average age of Oaxaca households.
    # Note: The average should be computed over "all households whose State is Oaxaca".
    # If a household has multiple entries in ii_portad, do we average all ages or just one per household?
    # Standard interpretation: Average of the 'edad' values for rows where ent == 20.
    
    # Step 1: Calculate average age for Oaxaca (ent == 20)
    # Filter ii_portad for Oaxaca
    oaxaca_portad = df_portad[df_portad['ent'] == 20]
    
    # Calculate mean age. If there are multiple rows per household, this is the mean of all ages in Oaxaca.
    avg_age_oaxaca = oaxaca_portad['edad'].mean()
    
    # Step 2: Identify households where "HHM owns motor vehicle?" is Yes.
    # This corresponds to ah03d == 1 in ii_ah.
    # We need to find unique folios where ah03d == 1.
    # Note: There might be multiple rows per folio in ii_ah. We should check if ANY row for a folio has ah03d == 1.
    # Or perhaps the question implies the specific record where the HHM is interviewed.
    # Given the ambiguity, the safest bet for "households for which the answer... is Yes" is that the household has at least one record with Yes.
    # However, usually, these questions target a specific row. Let's look at the sample.
    # Sample ii_ah for '000010AP00': ah03d is 3.0 (No).
    # Sample ii_ah for '000010BP03': ah03d is 3.0 (No).
    # Sample ii_ah for '000020AP00': ah03d is 3.0 (No).
    # Wait, the sample shows 'ah03d' as 3.0 for all. Let's re-read the metadata.
    # "ah03d" means: HHM owns motor vehicle?. Possible values: 1: Yes, 3: No.
    # So we filter for ah03d == 1.
    
    # Let's assume we need to select rows from ii_ah where ah03d == 1.
    # Then join with ii_portad to get 'edad' and 'ent'.
    # Then filter where 'ent' is Oaxaca (20) AND 'edad' < avg_age_oaxaca.
    # But the question says "whose 'Age Interviewed' is less than the average...".
    # This implies we filter the households (or individuals representing them) based on age.
    # And we need to return "all their recorded information".
    # This likely means returning the rows from ii_ah (and possibly ii_portad) that satisfy the conditions.
    # But the primary filter "HHM owns motor vehicle?" is on ii_ah.
    # The age filter is on ii_portad.
    # We need to join them on 'folio'.
    
    # Let's construct the query:
    # 1. Filter ii_ah for ah03d == 1.
    # 2. Join with ii_portad on 'folio'.
    # 3. Filter the joined result for 'ent' == 20 (Oaxaca).
    # 4. Filter the joined result for 'edad' < avg_age_oaxaca.
    # 5. Return the result.
    
    # Wait, the average is computed over "all households whose State is Oaxaca".
    # Does "household" mean unique folio? Or all rows?
    # "computed over all households" usually implies the set of households.
    # If a household has multiple members, do we count them once?
    # Given the data structure, 'ent' is in ii_portad. If a household has multiple members, they might all have the same 'ent'.
    # Let's assume the average is calculated on the 'edad' column of all rows in ii_portad where ent == 20.
    # This is the most straightforward interpretation without complex deduplication logic which isn't specified.
    
    # Refined Plan:
    # 1. Calculate avg_age = mean(edad) for rows in ii_portad where ent == 20.
    # 2. Filter ii_ah for ah03d == 1.
    # 3. Join filtered ii_ah with ii_portad on 'folio'.
    # 4. Filter joined data for ent == 20 (to ensure the household is in Oaxaca, though the age filter might implicitly handle it if we assume the age belongs to the household).
    #    Actually, the condition is "whose Age Interviewed is less than...". The "whose" refers to the households.
    #    So we need the age of the household. If multiple ages exist, which one?
    #    Usually, in such datasets, the 'edad' of the head of household is the representative.
    #    However, without a flag, we might just take the average age of the Oaxaca population as the threshold and compare individual ages.
    #    The phrasing "whose 'Age Interviewed' is less than..." suggests comparing the specific 'edad' value of the record to the threshold.
    #    So: Join -> Filter ent==20 -> Filter edad < avg_age.
    
    # Let's execute this logic.
    
    # Filter ii_ah for motor vehicle ownership
    df_ah_motor = df_ah[df_ah['ah03d'] == 1.0]
    
    # Merge with ii_portad
    # Keep all columns from both, but we need to handle potential duplicates if a folio has multiple ls in portad.
    # The join will create a cartesian product if a folio has multiple ls in portad and multiple ls in ah.
    # But ah is per individual (ls) too? The sample shows 'ls' in portad and 'folio' in ah.
    # ii_ah has 'folio' and 'ls' (implied by the structure of survey data, though 'ls' is not in the column list of ii_ah in the schema provided? 
    # Wait, looking at ii_ah schema: COLUMNS: ['ah03a', ..., 'folio', 'ls']. Yes, 'ls' is there.
    # So ii_ah is also per individual.
    # So we join on 'folio'.
    
    merged_df = df_ah_motor.merge(df_portad, on='folio', how='inner')
    
    # Filter for Oaxaca (ent == 20)
    # Note: The average was calculated over Oaxaca. We should also ensure the specific household is in Oaxaca.
    oaxaca_mask = merged_df['ent'] == 20
    
    # Filter for age < average
    age_mask = merged_df['edad'] < avg_age_oaxaca
    
    result_df = merged_df[oaxaca_mask & age_mask]
    
    # The question asks to "Give all their recorded information".
    # This implies returning the rows that match.
    # The columns should be from the tables involved.
    # We can return the merged dataframe.
    
    return result_df