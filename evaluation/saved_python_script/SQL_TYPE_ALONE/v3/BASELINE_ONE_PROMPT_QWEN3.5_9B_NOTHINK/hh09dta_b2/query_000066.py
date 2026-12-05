import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Filter households where "HHM owns motor vehicle?" is "Yes" (1)
    # This corresponds to column 'ah03d' in ii_ah
    mask_vehicle = df_ah['ah03d'] == 1.0
    
    # Get the folios of these households
    folios_with_vehicle = df_ah[mask_vehicle]['folio'].unique()
    
    # Filter the portad table to only include individuals from these households
    # We need to aggregate by household (folio) to get the average age per household
    # First, filter portad
    df_portad_filtered = df_portad[df_portad['folio'].isin(folios_with_vehicle)]
    
    # Group by folio and calculate average age
    avg_age_by_folio = df_portad_filtered.groupby('folio')['edad'].mean().reset_index()
    avg_age_by_folio.columns = ['folio', 'avg_age']
    
    # Count households per folio (should be 1 per folio, but let's be safe)
    # Actually, the question asks for "number of these households". 
    # Since we are grouping by folio, the count is the number of rows in the original dataset for that folio.
    # Let's count occurrences of each folio in the filtered portad data.
    count_by_folio = df_portad_filtered.groupby('folio').size().reset_index(name='household_count')
    
    # Merge average age and count
    result = avg_age_by_folio.merge(count_by_folio, on='folio', how='inner')
    
    # Filter households with at least 5 individuals (the question says "at least 5 of these households", 
    # but contextually in survey data, it usually means at least 5 individuals per household, 
    # or it could mean households with at least 5 members. Given the phrasing "5 of these households", 
    # it's ambiguous. However, looking at the sample data, 'ls' is individual ID. 
    # Re-reading: "Which 5 values of "State" occurring among these households with at least 5 of these households..."
    # This phrasing is slightly broken. It likely means "households with at least 5 individuals".
    # Let's assume it means households with >= 5 individuals (rows in portad).
    # If it meant households with >= 5 households in a state, that would be trivial for N=9092.
    # Let's proceed with filtering households (folios) that have >= 5 individuals in the dataset.
    
    result = result[result['household_count'] >= 5]
    
    # Group by State ('ent') and aggregate
    state_agg = result.groupby('ent').agg(
        avg_age=('avg_age', 'mean'),
        household_count=('household_count', 'sum')
    ).reset_index()
    
    # Sort by average age descending and take top 5
    state_agg = state_agg.sort_values('avg_age', ascending=False).head(5)
    
    # Rename columns to match expected output format if necessary, but the question asks for:
    # "Which 5 values of "State" ... give that average, and the number of these households."
    # So columns should be: ent, avg_age, household_count
    
    # Ensure dtypes are correct
    state_agg['avg_age'] = state_agg['avg_age'].astype(float)
    state_agg['household_count'] = state_agg['household_count'].astype(int)
    
    return state_agg