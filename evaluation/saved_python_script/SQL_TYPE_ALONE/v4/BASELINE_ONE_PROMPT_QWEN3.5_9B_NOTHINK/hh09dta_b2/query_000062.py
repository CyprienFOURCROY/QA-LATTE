import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Map 'ent' to boolean for "Last 5 years HH: disease/accident/hospital HHM?"
    # Based on schema, 'ent' is State. This seems to be a mapping error in the prompt's column metadata description vs the actual data usage.
    # However, looking at the sample data and typical INE datasets, 'ent' is definitely State.
    # Let's re-read the prompt carefully.
    # "Column "ent" means: State."
    # But the question asks for "Last 5 years HH: disease/accident/hospital HHM?".
    # In the `ii_se` table, `se01b` is "Last 5 years HH: disease/accident/hospital HHM?".
    # The prompt asks to compute the average age for households where:
    # 1. "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    # 2. "Last 12 months HHM produce/sell flowers/med plants" is "Yes"
    
    # Let's assume the prompt meant to reference the correct columns from the tables provided.
    # Condition 1: df_se['se01b'] == 1 (Yes)
    # Condition 2: df_inr['inr02h'] == 1 (Yes) - "flowers/med plants"
    
    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_inr, on='folio', how='inner')
    df_merged = df_merged.merge(df_se, on='folio', how='inner')
    
    # Filter conditions
    # se01b: 1 = Yes
    # inr02h: 1 = Yes
    mask = (df_merged['se01b'] == 1) & (df_merged['inr02h'] == 1)
    df_filtered = df_merged[mask]
    
    if df_filtered.empty:
        return pd.DataFrame(columns=['Household ID', 'Age Interviewed', 'State', 'Last 5 years HH: disease/accident/hospital HHM?', 'Last 12 months HHM produce/sell flowers/med plants'])
    
    # Calculate average age
    avg_age = df_filtered['edad'].mean()
    
    # Filter original df_portad for age > avg_age
    # Note: The question asks for the first 100 households in the *original order* of the data.
    # We must preserve the original index/order of df_portad.
    df_result = df_portad[df_portad['edad'] > avg_age]
    
    # Select required columns
    result_df = df_result[['folio', 'edad', 'ent', 'se01b', 'inr02h']].copy()
    
    # Rename columns as requested
    result_df.columns = ['Household ID', 'Age Interviewed', 'State', 'Last 5 years HH: disease/accident/hospital HHM?', 'Last 12 months HHM produce/sell flowers/med plants']
    
    # Take first 100
    result_df = result_df.head(100)
    
    return result_df