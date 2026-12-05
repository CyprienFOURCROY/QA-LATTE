import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se_enriched = tables["ii_se_enriched"]
    df_vlh = tables["ii_vlh"]

    # 1. Identify households meeting the primary criteria (Lost total crop = Yes AND Sold good HH events = Sold any asset)
    target_condition = (df_se_enriched['se01e'] == '1') & (df_se_enriched['se05_1b'] == '2')
    df_target = df_se_enriched[target_condition].copy()

    # 2. Calculate the average "Age in which he arrived in house?" (vlh03) for households where "Last 5 years HH: lost total crop" is "No" (se01e == '3')
    df_avg_group = df_se_enriched[df_se_enriched['se01e'] == '3'].copy()
    
    # Calculate the mean of vlh03, ignoring NaNs
    avg_age = df_avg_group['vlh03'].mean()

    # Handle case where average might be NaN if the group is empty, although unlikely given N_ROWS=9092
    if pd.isna(avg_age):
        # If the average cannot be calculated, no households will meet the criteria
        return pd.DataFrame({
            "Household ID": [],
            "Last 5 years HH: lost total crop": [],
            "Sold good HH events": [],
            "Age in which he arrived in house?": []
        })

    # 3. Join target households with vlh data to get vlh03 (Age in which he arrived in house?)
    df_merged = pd.merge(df_target[['folio', 'se01e', 'se05_1b']], 
                          df_vlh[['folio', 'vlh03']], 
                          on='folio', 
                          how='inner')

    # 4. Filter households where vlh03 is greater than the calculated average age
    df_result = df_merged[df_merged['vlh03'] > avg_age].copy()

    # 5. Select and format the final output columns
    result = df_result[[
        'folio', 
        'se01e', 
        'se05_1b', 
        'vlh03'
    ]].rename(columns={
        'folio': 'Household ID',
        'se01e': 'Last 5 years HH: lost total crop',
        'se05_1b': 'Sold good HH events',
        'vlh03': 'Age in which he arrived in house?'
    })

    return result