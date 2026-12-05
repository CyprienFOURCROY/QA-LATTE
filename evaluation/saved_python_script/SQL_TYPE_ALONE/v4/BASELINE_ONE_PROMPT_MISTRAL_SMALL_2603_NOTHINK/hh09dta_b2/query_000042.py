import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Calculate average age for households with "Total debts + interests" = "Value"
    avg_age = df_portad[df_portad['folio'].isin(df_crh[df_crh['crh04_1'] == 1.0]['folio'])]['edad'].mean()

    # Filter households with "HHM owns motor vehicle?" = "Yes"
    motor_vehicle_yes = df_ah[df_ah['ah03d'] == 1.0]['folio']

    # Filter households with "Last 5 years HH: lost total crop" = "No"
    lost_crop_no = df_se[df_se['se01e'] == 3.0]['folio']

    # Filter households with "Last 12 months HHM produce/sell honey" = "No"
    honey_no = df_inr[df_inr['inr02i'] == 3.0]['folio']

    # Filter households with "Total debts + interests" = "Value"
    debts_value = df_crh[df_crh['crh04_1'] == 1.0]['folio']

    # Combine all filters
    filtered_folios = motor_vehicle_yes.intersection(lost_crop_no).intersection(honey_no).intersection(debts_value)

    # Filter portad for these households and age < avg_age
    result = df_portad[df_portad['folio'].isin(filtered_folios) & (df_portad['edad'] < avg_age)]

    # Merge with other tables to get required columns
    result = result.merge(df_ah[['folio', 'ah03d']], on='folio', how='left')
    result = result.merge(df_se[['folio', 'se01e']], on='folio', how='left')
    result = result.merge(df_inr[['folio', 'inr02i']], on='folio', how='left')
    result = result.merge(df_crh[['folio', 'crh04_2']], on='folio', how='left')

    # Rename columns for clarity
    result = result.rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'ent': 'State',
        'crh04_2': 'Total debts + interests',
        'ah03d': 'HHM owns motor vehicle?',
        'se01e': 'Last 5 years HH: lost total crop',
        'inr02i': 'Last 12 months HHM produce/sell honey'
    })

    # Map values to meaningful labels
    state_map = {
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

    motor_vehicle_map = {1.0: 'Yes', 3.0: 'No'}
    lost_crop_map = {1.0: 'Yes', 3.0: 'No'}
    honey_map = {1.0: 'Yes', 3.0: 'No'}

    result['State'] = result['State'].map(state_map)
    result['HHM owns motor vehicle?'] = result['HHM owns motor vehicle?'].map(motor_vehicle_map)
    result['Last 5 years HH: lost total crop'] = result['Last 5 years HH: lost total crop'].map(lost_crop_map)
    result['Last 12 months HHM produce/sell honey'] = result['Last 12 months HHM produce/sell honey'].map(honey_map)

    # Select and order columns
    result = result[['Household ID', 'Age Interviewed', 'State', 'Total debts + interests',
                     'HHM owns motor vehicle?', 'Last 5 years HH: lost total crop',
                     'Last 12 months HHM produce/sell honey']]

    # Sort by Age Interviewed ascending and take top 7
    result = result.sort_values('Age Interviewed', ascending=True).head(7)

    return result