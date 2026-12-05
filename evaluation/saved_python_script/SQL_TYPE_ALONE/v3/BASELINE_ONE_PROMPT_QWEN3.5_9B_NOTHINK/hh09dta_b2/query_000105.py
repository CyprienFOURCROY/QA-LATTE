import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    
    # Filter for non-ag business owned/shared = Yes (nna01 == 1)
    # Note: The sample shows nna01 as 2.0 for 'No' and 1.0 for 'Yes' based on metadata.
    # Metadata: "1: Yes", "2: No".
    mask_nna = df_nna['nna01'] == 1.0
    
    # Filter for Total debts + interests = Value (crh04_1 == 1)
    # Metadata: "1: Value", "8: DK".
    mask_crh_debt_type = df_crh['crh04_1'] == 1.0
    
    # Filter for Value pesos total debts + interests > 0
    mask_crh_debt_val = df_crh['crh04_2'] > 0.0
    
    # Filter for Age Interviewed >= 30
    mask_age = df_portad['edad'] >= 30.0
    
    # Merge tables on 'folio'
    # Start with portad
    df = df_portad.merge(df_nna, on='folio', how='inner')
    df = df.merge(df_crh, on='folio', how='inner')
    
    # Apply all filters
    df_filtered = df[mask_nna] & mask_crh_debt_type & mask_crh_debt_val & mask_age
    
    # Group by 'ent' (State) and calculate average of 'crh04_2' and count
    result = df_filtered.groupby('ent')['crh04_2'].agg(['mean', 'count']).reset_index()
    result.columns = ['ent', 'average_debt', 'household_count']
    
    # Sort by average_debt descending and take top 10
    result = result.sort_values(by='average_debt', ascending=False).head(10)
    
    # Map 'ent' codes to state names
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
    
    result['State'] = result['ent'].map(state_map)
    result = result[['State', 'average_debt', 'household_count']]
    
    return result