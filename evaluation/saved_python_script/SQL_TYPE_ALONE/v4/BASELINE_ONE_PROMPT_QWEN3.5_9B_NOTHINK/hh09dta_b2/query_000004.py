import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes"
    # In the sample data, this corresponds to se01c == 1.0
    # We join on 'folio'
    merged = df_portad.merge(df_ah, on='folio', how='inner')
    
    # Filter for unemployment event (se01c == 1.0)
    # Note: The sample shows se01c as 3.0 (No) for the first row. We assume 1.0 is Yes.
    filtered = merged[merged['se01c'] == 1.0]
    
    # Map 'ent' to State names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Create a new column with state names
    filtered['State'] = filtered['ent'].map(state_map)
    
    # Group by State and count total households
    state_counts = filtered.groupby('State').size().reset_index(name='total_households')
    
    # Filter for households with recorded "Value living house" (ah04a_2 is not NaN)
    # Note: ah04a_2 is the value column. If it's NaN, it's not recorded.
    # We need to count how many of the filtered households have a non-NaN ah04a_2.
    # We can do this by grouping again or using sum on a boolean mask.
    
    # Let's create a boolean mask for having a recorded value
    has_value = filtered['ah04a_2'].notna()
    
    # Count per state
    value_counts = filtered.groupby('State')['ah04a_2'].apply(lambda x: (x.notna()).sum()).reset_index(name='households_with_value')
    
    # Merge the counts
    result = state_counts.merge(value_counts, on='State', how='left')
    
    # Fill NaN in value counts with 0 if a state has no households with values
    result['households_with_value'] = result['households_with_value'].fillna(0).astype(int)
    
    # Sort by total_households descending and take top 10
    result = result.sort_values('total_households', ascending=False).head(10)
    
    # Select and rename columns to match expected output format (though prompt doesn't specify exact col names, just asks for them)
    # The question asks for: State, number of households (total), number with recorded value.
    # Let's name them clearly.
    result = result[['State', 'total_households', 'households_with_value']]
    
    return result