import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Calculate average age interviewed
    avg_age = df_portad['edad'].mean()
    
    # Filter households where HHM owns electronic device (ah03e == 1)
    electronic_device_households = df_ah[df_ah['ah03e'] == 1.0]['folio'].unique()
    
    # Filter portad for these households and age > average
    filtered_portad = df_portad[
        (df_portad['folio'].isin(electronic_device_households)) &
        (df_portad['edad'] > avg_age)
    ]
    
    # Get households with highest age interviewed
    max_age = filtered_portad['edad'].max()
    result = filtered_portad[filtered_portad['edad'] == max_age][['folio', 'edad', 'rel']]
    
    # Rename columns to match requested output
    result = result.rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed', 'rel': 'Feel safe at home?'})
    
    return result