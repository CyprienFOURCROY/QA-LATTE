import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Filter households: State == 'Oaxaca' and Age >= 18
    # Note: 'ent' is float32, so we compare directly. 'edad' is float32.
    mask_state = df_portad['ent'] == 20.0
    mask_age = df_portad['edad'] >= 18.0
    df_filtered = df_portad[mask_state & mask_age]

    # Filter CRH for the specific condition to calculate the average threshold
    # Conditions:
    # 1. State == 'Oaxaca' (from portad)
    # 2. Age >= 18 (from portad)
    # 3. crh02_1 == 1.0 (Value)
    # 4. crh02_2 > 0.0
    mask_crh_base = df_filtered['folio'].isin(df_filtered['folio']) # Always true for this subset
    # We need to join CRH data to apply the filters correctly based on folio
    df_merged_base = df_filtered.merge(df_crh[['folio', 'crh02_1', 'crh02_2']], on='folio', how='inner')
    
    mask_crh_val = df_merged_base['crh02_1'] == 1.0
    mask_crh_amt = df_merged_base['crh02_2'] > 0.0
    df_base_calc = df_merged_base[mask_crh_val & mask_crh_amt]

    # Calculate the average of crh02_2 for this subset
    avg_debt = df_base_calc['crh02_2'].mean()

    # Now filter the main set (df_filtered) for the debt condition
    # We need to join CRH again to check the debt amount
    df_merged_main = df_filtered.merge(df_crh[['folio', 'crh02_1', 'crh02_2']], on='folio', how='inner')
    
    # Apply debt conditions: crh02_1 == 1.0 AND crh02_2 >= avg_debt
    mask_debt = (df_merged_main['crh02_1'] == 1.0) & (df_merged_main['crh02_2'] >= avg_debt)
    df_debt_filtered = df_merged_main[mask_debt]

    # Filter VLH for "Feel safe at home?"
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    mask_safe = (df_debt_filtered['folio'].isin(df_debt_filtered['folio'])) # Placeholder
    # Join VLH
    df_final = df_debt_filtered.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    
    # Filter for 'Very safe' (1) or 'Safe' (2)
    mask_feel_safe = (df_final['vlh04'] == 1.0) | (df_final['vlh04'] == 2.0)
    df_result = df_final[mask_feel_safe]

    # Count households for each value of 'vlh04'
    counts = df_result['vlh04'].value_counts().sort_values(ascending=False)

    # Prepare output
    result_list = []
    for val, count in counts.items():
        # Map back to text description if needed, but question asks for "value of 'Feel safe at home?'"
        # The question asks: "For each value of 'Feel safe at home?' occurring among these households..."
        # Usually implies the category name or the code. Given the context of "value", and the options are "Very safe" / "Safe",
        # I will provide the text description as the value in the output column to be clear, 
        # or the code if strictly numerical. Let's look at the phrasing: "For each value of 'Feel safe at home?'".
        # In the schema, vlh04 is the column. The values are 1, 2, 3, 4.
        # However, the question describes the options: "Very safe" or "Safe".
        # I will output the text description as the 'value' column to be most helpful, 
        # mapping 1->'Very safe', 2->'Safe'.
        
        if val == 1.0:
            label = 'Very safe'
        elif val == 2.0:
            label = 'Safe'
        else:
            label = str(val)
        
        result_list.append({'value': label, 'count': int(count)})

    return pd.DataFrame(result_list)