import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge tables on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    motor_vehicle_owners = merged[merged['ah03d'] == 1.0]

    # Group by state (ent) and calculate average age and count
    result = motor_vehicle_owners.groupby('ent').agg(
        average_age=('edad', 'mean'),
        num_households=('ent', 'size')
    ).reset_index()

    # Sort by average_age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    # Map state codes to names for clarity (optional, but helps interpretation)
    state_mapping = {
        2.0: 'Baja California',
        3.0: 'Baja California Sur',
        4.0: 'Campeche',
        5.0: 'Coahuila',
        6.0: 'Colima',
        7.0: 'Chiapas',
        9.0: 'Distrito Federal',
        10.0: 'Durango',
        11.0: 'Guanajuato',
        12.0: 'Guerrero',
        13.0: 'Hidalgo',
        14.0: 'Jalisco',
        15.0: 'Estado de México',
        16.0: 'Michoacán',
        17.0: 'Morelos',
        18.0: 'Nayarit',
        19.0: 'Nuevo León',
        20.0: 'Oaxaca',
        21.0: 'Puebla',
        22.0: 'Querétaro',
        25.0: 'Sinaloa',
        26.0: 'Sonora',
        28.0: 'Tamaulipas',
        29.0: 'Tlaxcala',
        30.0: 'Veracruz',
        31.0: 'Yucatán',
        32.0: 'Zacatecas'
    }
    result['state_name'] = result['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = result[['state_name', 'average_age', 'num_households']].rename(
        columns={'state_name': 'State', 'average_age': 'Average Age Interviewed', 'num_households': 'Number of Households'}
    )

    return result