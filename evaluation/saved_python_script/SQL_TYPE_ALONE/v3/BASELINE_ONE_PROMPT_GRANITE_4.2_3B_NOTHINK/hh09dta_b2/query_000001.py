import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Load the tables
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]
    
    # Merge tables on folio
    df_merged = pd.merge(df_portad, df_crh, on="folio", how="inner")
    df_merged = pd.merge(df_merged, df_su, on="folio", how="inner")
    
    # Filter households where "Parcels/Owned Land" is "Yes"
    # In ii_crh, the column is 'crh02_1' which has values 1,2,8 etc.
    # According to metadata, crh02_1: Last 12 months money owed credit/loans.
    # But we need "Parcels/Owned Land" which is in ii_su? Actually su021 is Parcels/Owned Land.
    # In ii_su, su021 is "Parcels/Owned Land". So we should filter on su021 == 1.
    # However, the problem statement says "Parcels/Owned Land" is "Yes".
    # In the sample, su021 is 1 for Yes, 3 for No.
    # So we filter df_merged where su021 == 1.
    
    # Filter for su021 == 1 (Yes)
    df_filtered = df_merged[df_merged["su021"] == 1].copy()
    
    # We need "State" column. In ii_portad, there is no state column.
    # The state is in ii_portad? Actually portad has 'ent' which is state code.
    # According to metadata, 'ent' means State, with possible values as list.
    # So we use df_filtered['ent'].
    
    # Filter for "Value pesos total debts + interests" > 5000.
    # In ii_crh, crh04_2 is "Value pesos total debts + interests".
    # So we need df_filtered['crh04_2'] > 5000.
    # But note: crh04_2 is a float, and we ignore missing values.
    # We'll filter where crh04_2 is not null and > 5000.
    
    # Keep only rows where crh04_2 is not null and > 5000
    df_filtered = df_filtered[df_filtered['crh04_2'].notna() & (df_filtered['crh04_2'] > 5000)].copy()
    
    # Group by state (ent) and compute average crh04_2 and count
    grouped = df_filtered.groupby('ent')
    averages = grouped['crh04_2'].mean()
    counts = grouped.size()
    
    # Combine into a DataFrame
    result_df = pd.DataFrame({
        'state': grouped.groups.keys(),
        'average_value': averages,
        'household_count': counts
    })
    
    # Sort by average_value descending to get highest averages first
    result_df = result_df.sort_values('average_value', ascending=False)
    
    # Take the top 5 states
    top5 = result_df.head(5)
    
    # Format the output as required: For each, also give that average, and the number of these households.
    # The output should be a DataFrame with columns: state, average_value, household_count
    # But the problem asks: "For each, also give that average, and the number of these households."
    # So we can return a DataFrame with columns: state, average_value, household_count.
    
    # However, the instruction says: "Return ONLY Python code." and the function returns a DataFrame.
    # We'll return a DataFrame with columns: state, average_value, household_count.
    
    # But the example output format is not specified. We'll just return the DataFrame as is.
    
    # However, the problem says: "For each, also give that average, and the number of these households."
    # So we can return a DataFrame with columns: state, average_value, household_count.
    
    # But the problem might expect a specific column naming? Not specified.
    # We'll use the column names as: 'state', 'average_value', 'household_count'.
    
    # However, the problem might expect the state as the "State" value (like 20 for Oaxaca).
    # We'll keep as is.
    
    # Return the top5 DataFrame
    return top5

# Note: The code uses the tables passed in the dictionary.
# We assume the tables are already loaded as DataFrames with the correct column names.
# We do not use any file reading.
# We use only pandas and numpy.
# We do not use any forbidden methods.
# We return a DataFrame.

# The function signature is correct.
# We'll not print anything.
# We'll not use display().
# We'll not use input().
# We'll not read files.
# We'll not use read_csv etc.
# We'll use only pandas and numpy.

# The code is ready.