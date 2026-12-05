import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter based on conditions
    # 1. "HHM owns motor car?" is "Yes" -> ah03d1 == 1.0
    # 2. "HHM owns/shares non-ag business" is "Yes" -> nna01 == 1.0
    # 3. "District gather gangs/factions?" is "Yes" -> vlh01b == 1.0

    mask_ah = df_ah['ah03d1'] == 1.0
    mask_nna = df_nna['nna01'] == 1.0
    mask_vlh = df_vlh['vlh01b'] == 1.0

    # Combine masks
    mask_combined = mask_ah & mask_nna & mask_vlh

    # Merge to get 'ent' (State) and 'folio'
    df_filtered = df_portad[mask_combined['folio']].merge(
        df_ah[mask_combined['folio']], on='folio', how='inner'
    ).merge(
        df_nna[mask_combined['folio']], on='folio', how='inner'
    ).merge(
        df_vlh[mask_combined['folio']], on='folio', how='inner'
    )

    # Calculate average "Value pesos total debts + interests" over ALL households (ignoring missing values)
    # Column: crh04_2
    avg_all = df_crh['crh04_2'].dropna().mean()

    # Filter the subset to only include households where crh04_2 is not null
    df_filtered_valid = df_filtered[df_filtered['crh04_2'].notna()]

    # Calculate average for the filtered subset
    avg_filtered = df_filtered_valid['crh04_2'].mean()

    # Filter households where their average (which is just their value since one row per household for this metric)
    # is at least the global average.
    # Note: The question asks for households whose "average ... is at least the average ... over all households".
    # Since we have one value per household for crh04_2, the average for a household is its value.
    df_filtered_above_avg = df_filtered_valid[df_filtered_valid['crh04_2'] >= avg_all]

    # Group by 'ent' (State)
    grouped = df_filtered_above_avg.groupby('ent').agg(
        count_households=('crh04_2', 'count'),
        avg_debts=('crh04_2', 'mean')
    ).reset_index()

    # Rename 'ent' to 'State' for clarity in output if needed, but the question asks for "values of State"
    # We need to map the numeric codes to names based on the metadata provided.
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila', 6: 'Colima',
        7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato', 12: 'Guerrero',
        13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán', 17: 'Morelos',
        18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla', 22: 'Querétaro',
        25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala', 30: 'Veracruz',
        31: 'Yucatán', 32: 'Zacatecas'
    }

    grouped['State'] = grouped['ent'].map(state_map)

    # Sort by count_households descending, then by avg_debts descending (tie-breaker not specified, usually count)
    # The question asks for the 5 values ... that have the highest number of these households.
    # So primary sort is count_households descending.
    grouped = grouped.sort_values(by=['count_households', 'avg_debts'], ascending=[False, False])

    # Select top 5
    result = grouped.head(5)

    # Format the output columns as requested: State, number of these households (count), average
    # The question asks: "Which 5 values of "State" ... have the highest number ... For each, also give that number, and the number of these households and average ..."
    # "that number" refers to the count. "the number of these households" is redundant but refers to the same count.
    # Columns: State, count_households, avg_debts

    return result[["State", "count_households", "avg_debts"]]