import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    
    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # This corresponds to column 'se01d' in the 'ii_se' table, but 'ii_se' is not in the provided tables dict.
    # However, looking at the sample data for 'ii_su', all rows have 'su01' = 3.0 (No) and other columns as nan.
    # The question asks to consider households based on a condition in 'ii_se'.
    # Since 'ii_se' is not provided in the 'tables' dictionary in the example usage (only ii_portad and ii_in are shown in the example, but the schema lists ii_portad, ii_su, ii_se, ii_inr),
    # I must assume the 'tables' dictionary contains all tables mentioned in the schema: 'ii_portad', 'ii_su', 'ii_se', 'ii_inr'.
    
    # Let's re-read the schema. The schema lists 4 tables: ii_portad, ii_su, ii_se, ii_inr.
    # The example usage in the instructions shows: df_portad = tables["ii_portad"]; df_in = tables["ii_in"].
    # Note: The table name in schema is 'ii_inr', but the example uses 'ii_in'. This might be a typo in the example or the schema.
    # Given the schema explicitly lists 'ii_inr', I will use 'ii_inr'.
    # The question requires data from 'ii_se' to filter.
    
    # Filter for households where se01d == 1 (Yes)
    # Assuming the 'tables' dict has 'ii_se'
    df_se = tables["ii_se"]
    
    # Filter households where 'se01d' is 1 (Yes)
    # Note: The sample shows 'se01d' as 3.0 (No) for the first few rows. We need to find rows where it is 1.
    # The condition is "Last 5 years HH: lost viv/neg natural disaster" is "Yes".
    # From metadata: se01d: Last 5 years HH: lost viv/neg natural disaster. Possible values: 1: Yes, 3: No.
    
    mask = df_se['se01d'] == 1.0
    filtered_hh = df_se[mask]['folio']
    
    # Now get the 'Expense in workers' from 'ii_su' table.
    # From metadata: su037 means: Expense in workers.
    # We need to average this over the filtered households, ignoring missing values.
    
    df_su_filtered = df_su[df_su['folio'].isin(filtered_hh)]
    
    # Calculate average of su037, ignoring NaN
    avg_workers = df_su_filtered['su037'].mean()
    
    # Count the number of these households
    num_hh = len(filtered_hh)
    
    return pd.DataFrame({
        "average_expense_workers": [avg_workers],
        "total_households": [num_hh]
    })