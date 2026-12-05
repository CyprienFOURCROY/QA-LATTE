import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_crh, on='folio', how='inner')
    df = df.merge(df_inr, on='folio', how='inner')
    df = df.merge(df_se, on='folio', how='inner')
    df = df.merge(df_ah, on='folio', how='inner')

    # Map column names based on schema and metadata
    # "HHM owns motor vehicle?" -> ah03d
    # "Last 5 years HH: lost total crop" -> se01e
    # "Last 12 months HHM produce/sell honey" -> inr02i
    # "Total debts + interests" -> crh04_1
    # "Age Interviewed" -> edad
    # "State" -> ent
    # "Household ID" -> folio

    # Filter conditions
    # 1. HHM owns motor vehicle? = Yes (1)
    # 2. Last 5 years HH: lost total crop = No (3)
    # 3. Last 12 months HHM produce/sell honey = No (3)
    # 4. Total debts + interests = Value (1)
    
    mask = (
        (df['ah03d'] == 1) &
        (df['se01e'] == 3) &
        (df['inr02i'] == 3) &
        (df['crh04_1'] == 1)
    )
    
    df_filtered = df[mask].copy()

    # Calculate average age for the specific subset defined in the prompt
    # "computed over all households whose "Total debts + interests" is "Value", 
    # before keeping only those for which the answer to "HHM owns motor vehicle?" is "Yes", 
    # whose "Last 5 years HH: lost total crop" is "No", and whose "Last 12 months HHM produce/sell honey" is "No"
    
    # Step 1: Filter for "Total debts + interests" = Value
    df_debt_value = df[df['crh04_1'] == 1].copy()
    
    # Step 2: Compute average age on this set
    avg_age_debt_value = df_debt_value['edad'].mean()

    # Now apply the other filters to the already filtered set (df_filtered)
    # and ensure age < avg_age_debt_value
    df_final = df_filtered[df_filtered['edad'] < avg_age_debt_value].copy()

    # Select required columns
    result_cols = ['folio', 'edad', 'ent', 'crh04_1', 'ah03d', 'se01e', 'inr02i']
    df_result = df_final[result_cols].copy()

    # Rename columns to match the requested output format
    df_result.columns = ['Household ID', 'Age Interviewed', 'State', 'Total debts + interests', 
                         'HHM owns motor vehicle?', 'Last 5 years HH: lost total crop', 
                         'Last 12 months HHM produce/sell honey']

    # Sort by Age Interviewed ascending to get the lowest ones
    df_result = df_result.sort_values(by='Age Interviewed').reset_index(drop=True)

    # Return the first 7 rows if more than 7 exist, otherwise return all
    if len(df_result) > 7:
        df_result = df_result.head(7)

    return df_result