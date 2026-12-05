import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where Age > 30
    # Note: 'edad' is in ii_portad. We assume 'ls' (Individual ID) links individuals to households.
    # However, the question asks about "households". The tables ii_ah and ii_in have 'folio' (Household ID).
    # The ii_portad table has 'ls' (Individual ID) and 'folio' (Household ID).
    # We need to aggregate the age condition at the household level.
    # Assuming 'edad' represents the age of the respondent in the household.
    # If multiple rows exist per household (different individuals), we might need to check if ANY or ALL satisfy the condition.
    # Given the context of "Age Interviewed", it usually refers to the respondent. Let's assume we filter households where at least one respondent is > 30, or we aggregate.
    # A safer approach for "households whose Age Interviewed is greater than 30" is to check the max age in the household or assume the respondent's age.
    # Let's group by 'folio' and check if max(edad) > 30.
    
    df_portad_filtered = df_portad[df_portad['edad'] > 30].groupby('folio').agg({
        'edad': 'max',
        'ls': 'first' # Just to keep one row per household if needed, but we group by folio
    }).reset_index()
    
    # Actually, simpler: Just filter rows where edad > 30, then group by folio to get unique households.
    # But if a household has multiple people, and only one is > 30, does the household count?
    # "Consider the households whose 'Age Interviewed' is greater than 30". This implies the attribute of the household.
    # Usually, in these datasets, the respondent's age is the proxy. If any respondent is > 30, the household might be considered.
    # Let's assume the condition applies if the maximum age in the household is > 30.
    
    households_with_age = df_portad[df_portad['edad'] > 30].groupby('folio').size().reset_index(name='count')
    # This just counts rows. Let's get unique folios.
    households_with_age = df_portad[df_portad['edad'] > 30]['folio'].unique()
    df_portad_filtered = df_portad[df_portad['folio'].isin(households_with_age)]

    # Filter for "HHM owns motor car?" is "Yes"
    # Column in ii_ah: 'ah03d1'
    # Values: 1: Yes, 3: No
    df_ah_filtered = df_ah[df_ah['ah03d1'] == 1.0]
    households_with_car = df_ah_filtered['folio'].unique()

    # Filter for "Amount received directly Other Government Program" > 0
    # Column in ii_in: 'in02a10'
    # Note: The sample shows 'in02a10' can be 1540.0 or nan.
    # We need to handle NaNs.
    df_in_filtered = df_in[df_in['in02a10'] > 0.0]
    households_with_income = df_in_filtered['folio'].unique()

    # Intersection of all conditions
    valid_households = set(households_with_age) & set(households_with_car) & set(households_with_income)

    # Now, for these households, calculate the average "Value living house"
    # Column in ii_ah: 'ah04a_2'
    # We need to ignore missing values.
    
    # Filter ii_ah to only include valid households
    df_ah_valid = df_ah[df_ah['folio'].isin(valid_households)]
    
    # Calculate average of 'ah04a_2' per household
    avg_house_value = df_ah_valid.groupby('folio')['ah04a_2'].mean()
    
    # Get the top 3 households with highest average
    top_3 = avg_house_value.sort_values(ascending=False).head(3)
    
    # We need the "State" for these households.
    # State is in ii_portad column 'ent'.
    # We need to map the top 3 folios to their states.
    # Note: A household might have multiple entries in ii_portad. We should probably take the most common state or assume consistency.
    # Let's group by folio and take the mode or first value.
    
    df_portad_map = df_portad[df_portad['folio'].isin(top_3.index)].groupby('folio')['ent'].first().reset_index()
    
    # Merge with top_3 averages
    result = top_3.reset_index().merge(df_portad_map, on='folio', how='left')
    
    # Select columns: State (ent) and average (ah04a_2)
    # Rename columns for clarity if needed, but the question asks for "Which 3 values of State" and "that average".
    # Let's create a DataFrame with 'State' and 'average_value'
    
    result = result[['ent', 'ah04a_2']].rename(columns={'ent': 'State', 'ah04a_2': 'average_value'})
    
    # Ensure we have exactly 3 rows. If less than 3 households satisfy the condition, return what we have.
    # The question implies there are 3, but we handle the case gracefully.
    
    return result