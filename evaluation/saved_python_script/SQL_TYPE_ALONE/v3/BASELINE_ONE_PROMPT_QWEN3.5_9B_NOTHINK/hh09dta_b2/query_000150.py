import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]

    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    merged = merged.merge(df_vlh, on='folio', how='inner')
    merged = merged.merge(df_su, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')

    # Filter conditions
    # 1. "Feel safe at home?" (vlh04) is "Unsafe" (3) or "Very unsafe" (4)
    # 2. "HHM owns/shares non-ag business" (nna01) is "Yes" (1)
    # 3. "How much money has the household paid in the last 12 months" (crh03_1) is "Value" (1)
    
    mask = (
        (merged['vlh04'].isin([3, 4])) &
        (merged['nna01'] == 1) &
        (merged['crh03_1'] == 1)
    )
    
    filtered_df = merged[mask].copy()

    # Select columns for aggregation
    # 'ent' is state code, 'crh03_2' is value money paid in pesos
    agg_df = filtered_df[['ent', 'crh03_2']].dropna(subset=['crh03_2'])

    # Calculate average of crh03_2 grouped by ent
    avg_by_state = agg_df.groupby('ent')['crh03_2'].mean().reset_index()
    avg_by_state.columns = ['state_code', 'avg_paid']

    # Sort by average descending and take top 5
    top_5 = avg_by_state.sort_values('avg_paid', ascending=False).head(5)

    # Map state codes to names
    top_5['state_name'] = top_5['state_code'].map(state_map)

    # Select and order columns
    result = top_5[['state_name', 'avg_paid']].copy()

    return result