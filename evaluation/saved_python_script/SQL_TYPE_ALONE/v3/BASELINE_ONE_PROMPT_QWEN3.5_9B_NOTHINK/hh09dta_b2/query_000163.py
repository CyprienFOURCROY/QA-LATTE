import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    # Filter households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    # This corresponds to column 'vlh08a' in df_vlh
    mask_robbed = df_vlh['vlh08a'] == 1.0

    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    # This corresponds to column 'su01' in df_su
    mask_farming = df_su['su01'] == 1.0

    # Merge the tables on 'folio' to combine the conditions
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    df_merged = df_merged.merge(df_su, on='folio', how='inner')

    # Apply both filters
    df_filtered = df_merged[mask_robbed & mask_farming]

    # Group by 'ent' (State) and calculate the average 'edad' (Age Interviewed)
    result = df_filtered.groupby('ent')['edad'].mean().reset_index()
    result.columns = ['State', 'average_age']

    # Sort by average_age descending and take the top 3
    result = result.sort_values(by='average_age', ascending=False).head(3)

    # Reorder columns to match expected output format if necessary, though the prompt just asks for the values and averages.
    # The example output format suggests a specific column name might be expected or just the data.
    # Let's ensure the columns are 'State' and 'average_age' as derived.
    
    return result