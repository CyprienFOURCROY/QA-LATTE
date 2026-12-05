import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes" (1)
    # Column in ii_se is 'se01d'
    mask_disaster = df_se['se01d'] == 1.0
    df_filtered = df_se[mask_disaster]

    # Merge with other tables on 'folio'
    df_merged = df_filtered.merge(df_portad, on='folio', how='inner')
    df_merged = df_merged.merge(df_nna, on='folio', how='inner')
    df_merged = df_merged.merge(df_su, on='folio', how='inner')

    # Map state codes to names
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Filter for non-missing 'nna02' and 'su03'
    df_valid = df_merged.dropna(subset=['nna02', 'su03'])

    # Group by state_name
    grouped = df_valid.groupby('state_name')

    # Calculate averages
    results = []
    for name, group in grouped:
        avg_nna = group['nna02'].mean()
        avg_plots = group['su03'].mean()

        # Check condition: avg_plots > 1
        if avg_plots > 1:
            results.append({
                'state': name,
                'avg_nna': avg_nna,
                'avg_plots': avg_plots
            })

    # Create DataFrame
    df_results = pd.DataFrame(results)

    if df_results.empty:
        return pd.DataFrame(columns=['state', 'avg_nna', 'avg_plots'])

    # Sort by avg_nna descending and take top 5
    df_results = df_results.sort_values('avg_nna', ascending=False).head(5)

    return df_results