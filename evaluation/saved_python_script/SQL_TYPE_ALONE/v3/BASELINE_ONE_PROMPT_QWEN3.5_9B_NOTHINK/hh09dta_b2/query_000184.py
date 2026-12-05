import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # In ii_crh, this corresponds to column 'crh02_1'
    # Possible values: 1: Value, 2: Did not incur debts, 8: DK
    mask = df_crh['crh02_1'] == 1.0
    
    # Get the folios of these households
    valid_folios = df_crh.loc[mask, 'folio'].unique()
    
    # Filter the portad table to only include these households
    # Note: The sample shows 'ls' (Individual ID) varies, but 'folio' is the household ID.
    # We need to aggregate age by household.
    df_filtered = df_portad[df_portad['folio'].isin(valid_folios)]
    
    # Group by 'ent' (State) and calculate the mean of 'edad' (Age Interviewed)
    # We need to handle potential NaNs in 'edad' if any, though the sample shows floats.
    # The instruction asks for the average across these households.
    # Since 'edad' is per individual, we should average the ages of all individuals in those households.
    agg_result = df_filtered.groupby('ent')['edad'].mean().reset_index()
    agg_result.columns = ['ent', 'average_age']
    
    # Sort by average_age descending and take the top 5
    top_5 = agg_result.nlargest(5, 'average_age')
    
    # Map 'ent' to State names based on the metadata provided
    state_map = {
        2: 'Baja California',
        3: 'Baja California Sur',
        4: 'Campeche',
        5: 'Coahuila',
        6: 'Colima',
        7: 'Chiapas',
        9: 'Distrito Federal',
        10: 'Durango',
        11: 'Guanajuato',
        12: 'Guerrero',
        13: 'Hidalgo',
        14: 'Jalisco',
        15: 'Estado de México',
        16: 'Michoacán',
        17: 'Morelos',
        18: 'Nayarit',
        19: 'Nuevo León',
        20: 'Oaxaca',
        21: 'Puebla',
        22: 'Querétaro',
        25: 'Sinaloa',
        26: 'Sonora',
        28: 'Tamaulipas',
        29: 'Tlaxcala',
        30: 'Veracruz',
        31: 'Yucatán',
        32: 'Zacatecas'
    }
    
    top_5['State'] = top_5['ent'].map(state_map)
    
    # Select and order columns: State, average_age
    result = top_5[['State', 'average_age']].copy()
    
    return result