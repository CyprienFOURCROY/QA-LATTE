import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where "Entered force rob in business since 2005" is "No"
    # Based on metadata: vlh14a (Entered force rob in business since 2005) has value 3 for "No"
    # We assume the data contains 3.0 for "No" as per the sample and typical encoding.
    # If the data uses string '3' or other representations, we might need adjustment, 
    # but given dtypes are float32 and sample shows 3.0, we filter for 3.0.
    # However, looking at the sample for vlh14a, it's not present in the first 3 rows of ii_vlh sample provided?
    # Wait, the sample for ii_vlh shows up to vlh18a. Let's re-examine the sample.
    # The sample provided for ii_vlh does NOT include vlh14a. It stops at vlh18a.
    # But the schema lists vlh14a. The sample is just a sample.
    # The metadata says: vlh14a: Entered force rob in business since 2005. Possible values: 1: Yes, 3: No, 9: NA.
    # So we filter where vlh14a == 3.0.
    
    # First, merge portad and nna on folio
    df_merged = df_portad.merge(df_nna, on='folio', how='inner')
    
    # Filter for vlh14a == 3.0 (No)
    # We need to ensure vlh14a exists. If the column is missing in some rows due to data issues, 
    # we should handle it, but assuming the schema is correct and data is populated.
    # Also, check if vlh14a is present in the dataframe.
    if 'vlh14a' not in df_merged.columns:
        # Fallback if column is missing, though unlikely given schema
        return pd.DataFrame({"state": [], "count": []})
    
    df_filtered = df_merged[df_merged['vlh14a'] == 3.0]
    
    # We need households with a recorded "Last 12 months number non-ag business owned/shared"
    # This corresponds to nna02. "Recorded" implies not NaN.
    df_valid = df_filtered[df_filtered['nna02'].notna()]
    
    # Group by State (ent) and count
    # ent is the state code. We need to list them. The question asks for "number of these households" 
    # which is the count, and "what is the number of these households with a recorded..." which is also the count.
    # Wait, the question phrasing: "what is the number of these households with a recorded ... and the number of these households?"
    # This is slightly redundant. It likely means: For each state, count the households that satisfy the condition.
    # "List them from the highest to the lowest number of such households."
    # So we just need the count per state.
    
    result = df_valid.groupby('ent').size().reset_index(name='count')
    
    # Sort by count descending
    result = result.sort_values('count', ascending=False)
    
    # The question asks for "State". The column in the table is 'ent'.
    # Should we rename 'ent' to 'state'? The question says "For each value of 'State'".
    # The metadata maps 'ent' to State. It's safer to keep the column name as 'ent' or rename to 'state'.
    # Usually, in such QA tasks, if the column name in the table is 'ent', we might keep it or rename.
    # Let's rename to 'state' to match the question's terminology "value of 'State'".
    result = result.rename(columns={'ent': 'state'})
    
    return result