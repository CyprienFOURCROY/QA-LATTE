import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter for Oaxaca (ent == 20) and non-ag business owned/shared (nna01 == 1)
    # Note: The schema shows 'ent' as float32, so we compare with 20.0
    # The enriched text says 20 is Oaxaca.
    mask_state = df_portad['ent'] == 20.0
    mask_business = df_nna['nna01'] == 1.0
    
    # Join the two tables on 'folio'
    merged = df_portad[mask_state].merge(df_nna[mask_business], on='folio', how='inner')
    
    # Calculate the average age per household (folio)
    # The question asks for "average, across these households, of the 'Age Interviewed'"
    # Since 'edad' is in the individual record (ii_portad), and we are grouping by household (folio),
    # we need to average the 'edad' values for all individuals within each household.
    avg_age = merged.groupby('folio')['edad'].mean().reset_index()
    avg_age.columns = ['folio', 'avg_age']
    
    # The question asks to list them from highest to lowest average "Age Interviewed" per household.
    # It also says "For each value of 'State' occurring among these households".
    # However, since we filtered for ONLY Oaxaca (ent == 20), there is only one state value.
    # The phrasing "For each value of 'State'..." might be a template artifact or implying we should
    # group by state if there were multiple, but the filter restricts it to one.
    # Let's re-read carefully: "Consider the households whose 'State' is 'Oaxaca' ... For each value of 'State' occurring among these households..."
    # This implies the result should be grouped by State. Since all filtered rows are Oaxaca,
    # the result will have one row for Oaxaca.
    
    # Wait, maybe the question implies: Filter by Oaxaca AND Business=Yes. Then, for each State (which is just Oaxaca),
    # calculate the average age.
    # Or does it mean: Filter by Business=Yes. Then for each State (including Oaxaca), calculate average age?
    # "Consider the households whose 'State' is 'Oaxaca' AND whose 'HHM owns/shares non-ag business' is 'Yes'."
    # This is a single set of households.
    # "For each value of 'State' occurring among these households..." -> The set of states in this filtered set is {Oaxaca}.
    # So we just need the average age for Oaxaca households that own non-ag business.
    
    # Let's assume the standard interpretation:
    # 1. Filter df_portad for ent == 20.
    # 2. Filter df_nna for nna01 == 1.
    # 3. Join.
    # 4. Group by 'folio' and calculate mean('edad').
    # 5. Group by 'ent' (State) and calculate mean of the previous 'avg_age'.
    # 6. Sort by that mean descending.
    
    # Step 4 & 5 combined:
    # We can group by ['folio', 'ent'] first? No, 'ent' is constant per row in portad.
    # Let's do:
    # 1. Filter.
    # 2. Group by 'folio' -> mean age.
    # 3. Group by 'ent' -> mean of mean ages.
    
    # Actually, simply grouping by 'ent' and taking the mean of 'edad' directly on the filtered dataframe
    # is mathematically equivalent to averaging the household averages if the number of individuals per household
    # is constant, but here it's not.
    # The question asks: "average, across these households, of the 'Age Interviewed'".
    # This phrasing "average ... across these households" usually implies:
    # For each household, calculate the average age of its members.
    # Then, for the group of households (grouped by State), calculate the average of those household averages.
    
    # Let's follow the strict interpretation:
    # 1. Filter.
    # 2. Group by 'folio', calculate mean('edad'). Call this 'household_avg_age'.
    # 3. Group by 'ent', calculate mean('household_avg_age').
    # 4. Sort descending.
    
    household_avg = merged.groupby('folio')['edad'].mean().reset_index()
    household_avg.columns = ['folio', 'household_avg_age']
    
    # Now group by State (ent)
    result = household_avg.groupby('ent')['household_avg_age'].mean().reset_index()
    result.columns = ['ent', 'avg_age']
    
    # Sort by avg_age descending
    result = result.sort_values(by='avg_age', ascending=False)
    
    # Map ent to State name? The question asks to list them. Usually, keeping the code value or mapping is fine.
    # The example output format isn't specified for the column name, but 'State' or 'ent' is appropriate.
    # Let's keep 'ent' as the identifier or rename to 'State'.
    # Given the prompt mentions "State" explicitly, let's rename.
    result = result.rename(columns={'ent': 'State'})
    
    # Ensure float type for age
    result['avg_age'] = result['avg_age'].astype(float)
    
    return result