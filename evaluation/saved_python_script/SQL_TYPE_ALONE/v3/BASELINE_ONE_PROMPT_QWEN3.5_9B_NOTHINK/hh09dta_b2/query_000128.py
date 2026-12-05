import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter for State == 20 (Oaxaca)
    # Note: The metadata says 20 is Oaxaca.
    oaxaca_mask = df_portad['ent'] == 20
    
    # Filter for "Last 12 months HHM produce/sell dairy food" == Yes (1)
    # Column is inr02a
    dairy_mask = df_inr['inr02a'] == 1.0
    
    # Filter for "HHM use a plot/land for showing/farming/vegetable" == Yes (1)
    # Column is su01
    land_mask = df_su['su01'] == 1.0
    
    # Merge all tables on 'folio'
    merged = df_portad.merge(df_inr, on='folio', how='inner')
    merged = merged.merge(df_su, on='folio', how='inner')
    
    # Apply all filters
    filtered = merged[oaxaca_mask & dairy_mask & land_mask]
    
    # The question asks: "For each value of 'State' occurring among these households..."
    # Since we already filtered for State == 20 (Oaxaca), there is only one state value.
    # However, to be robust and follow the "groupby" pattern implied by "For each value...",
    # we group by the 'ent' column.
    
    # Count total households per state
    total_counts = filtered.groupby('ent').size().reset_index(name='total_households')
    
    # Count households with recorded "Expense in chemical fertilizer"
    # Column is su231. "Recorded" usually means not NaN.
    # We need to count rows where su231 is not null.
    # Since we are grouping, we can sum the boolean mask (notna) for each group.
    fertilizer_counts = filtered.groupby('ent')['su231'].notna().sum().reset_index(name='households_with_fertilizer_expense')
    
    # Merge the counts
    result = total_counts.merge(fertilizer_counts, on='ent', how='inner')
    
    # Rename columns to match expected output format if necessary, but the prompt doesn't specify exact column names.
    # I will use descriptive names.
    result.columns = ['state', 'number_of_households', 'number_with_fertilizer_expense']
    
    return result