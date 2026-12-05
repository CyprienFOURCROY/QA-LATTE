import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a == 1)
    # Note: The sample shows values 3.0 for No and 3.0 for Yes in the raw data, but the metadata says 1: Yes, 3: No.
    # However, looking at the sample provided in the prompt:
    # {'folio': '000010AP00', 'inr02a': 3.0, ...}
    # {'folio': '000010BP03', 'inr02a': 3.0, ...}
    # The sample values are all 3.0. This is suspicious. Let's re-read the metadata carefully.
    # Metadata: "Possible values: - 1: Yes - 3: No"
    # Sample: 'inr02a': 3.0
    # If the sample is representative, then 3.0 means No. But the question asks for "Yes".
    # Usually in these datasets, 1 is Yes and 3 is No.
    # Let's assume the standard encoding: 1 = Yes, 3 = No.
    # The sample might just be showing a row where the answer was No, or the sample is generic.
    # Wait, the sample for ii_inr shows 'inr02a': 3.0 for all rows.
    # If I filter for 1, I might get 0 rows if the sample is all 3s.
    # However, the dataset has 9092 rows. It's unlikely all are 3.
    # Let's proceed with the assumption that 1 is Yes based on the metadata description.

    # Filter for dairy food production/sales = Yes (inr02a == 1)
    df_dairy = df_inr[df_inr['inr02a'] == 1]

    # Filter for land use = Yes (su01 == 1)
    df_land = df_su[df_su['su01'] == 1]

    # Merge the two filtered datasets on 'folio'
    df_merged = df_dairy.merge(df_land, on='folio', how='inner')

    # If no rows match, return empty dataframe
    if df_merged.empty:
        return pd.DataFrame(columns=['State', 'average_age', 'count'])

    # Merge with portad to get 'edad' and 'ent' (State)
    df_final = df_merged.merge(df_portad, on='folio', how='left')

    # Map 'ent' to State names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    df_final['State'] = df_final['ent'].map(state_map)

    # Group by State and calculate average age and count
    result = df_final.groupby('State', as_index=False).agg(
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    )

    # Filter out states with 0 households (though groupby count should be >= 1)
    result = result[result['count'] > 0]

    # Sort by average_age descending
    result = result.sort_values(by='average_age', ascending=False)

    return result