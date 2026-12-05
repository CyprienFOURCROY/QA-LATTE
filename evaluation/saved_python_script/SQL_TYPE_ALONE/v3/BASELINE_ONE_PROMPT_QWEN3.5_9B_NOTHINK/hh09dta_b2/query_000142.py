import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Merge all tables on folio
    df = df_portad.merge(df_se, on='folio', how='inner')
    df = df.merge(df_su, on='folio', how='inner')

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df[df['ent'] == 20].copy()

    # Calculate average "Expense in chemical fertilizer" (su01) for Oaxaca, ignoring NaN
    avg_fertilizer = df_oaxaca['su01'].dropna().mean()

    # Filter for households where su01 == 1 (Yes) AND su01 > avg_fertilizer
    # Note: The column name in schema is 'su01' for "HHM use a plot/land..."
    # And 'su01' in ii_su is also "Expense in chemical fertilizer" based on the enriched text description.
    # Wait, looking at the schema for ii_su:
    # 'su01': 'float32' -> Enriched: "HHM use a plot/land for showing/farming/vegetable"
    # 'su03': 'float32' -> Enriched: "# Total plots/pieces of land"
    # ...
    # 'su231': 'float32' -> Enriched: "Expense in chemical fertilizer"
    
    # Correction: The question asks for "HHM use a plot/land..." which is 'su01' in ii_su.
    # And "Expense in chemical fertilizer" which is 'su231' in ii_su.
    
    # Let's re-verify the column mapping from the schema provided:
    # TABLE: ii_su
    # COLUMNS: ['folio', 'su01', 'su03', 'su021', 'su022', 'su22a_1', 'su22a_2', 'su22b_1', 'su22b_2', 'su22c_1', 'su22c_2', 'su22d_1', 'su22d_21', 'su22e_1', 'su22e_21', 'su231', 'su232', 'su233', 'su234', 'su235', 'su236', 'su237', 'su238', 'su239', 'su2310', 'su2311_1']
    # Enriched text:
    # Column "su01" means: HHM use a plot/land for showing/farming/vegetable.
    # Column "su231" means: Expense in chemical fertilizer.
    
    # So the condition is: df['su01'] == 1 AND df['su231'] > avg_fertilizer
    
    # Filter data
    df_filtered = df_oaxaca[
        (df_oaxaca['su01'] == 1) & 
        (df_oaxaca['su231'] > avg_fertilizer) &
        (df_oaxaca['su231'].notna())
    ].copy()

    # Sort by Expense in chemical fertilizer (su231) descending
    df_filtered = df_filtered.sort_values(by='su231', ascending=False)

    # Select top 10
    result = df_filtered.head(10)

    # Reset index to be clean
    result = result.reset_index(drop=True)

    return result