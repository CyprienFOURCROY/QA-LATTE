import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Filter households where "Total debts + interests" is "Value" (crh04_1 == 1)
    crh_filtered = df_crh[df_crh['crh04_1'] == 1.0]

    # Filter for "Youths locality graffiti neighbors did something?" is "Very probable" or "Probable" (vlh01p in [1, 2])
    vlh_filtered = df_vlh[df_vlh['vlh01p'].isin([1.0, 2.0])]

    # Filter for "Last 12 months HHM produce/sell egg" is "Yes" (inr02d == 1)
    inr_filtered = df_inr[df_inr['inr02d'] == 1.0]

    # Merge the filtered dataframes on 'folio'
    merged = crh_filtered.merge(vlh_filtered, on='folio').merge(inr_filtered, on='folio')

    # Merge with portad to get state information
    merged = merged.merge(df_portad, on='folio')

    # Group by 'ent' (state) and count households
    grouped = merged.groupby('ent').size().reset_index(name='household_count')

    # Sort by household_count descending and take top 10
    top_10_states = grouped.sort_values('household_count', ascending=False).head(10)

    # Prepare result dataframe
    result = pd.DataFrame({
        'state': top_10_states['ent'],
        'household_count': top_10_states['household_count'],
        'household_count_with_year': np.nan,
        'average_debt_interests': np.nan
    })

    # For each state in top 10, calculate additional metrics
    for idx, row in top_10_states.iterrows():
        state = row['ent']
        state_data = merged[merged['ent'] == state]

        # Count households with recorded "Since what year lives in house" (vlh02_2 not null)
        count_with_year = state_data['vlh02_2'].notna().sum()

        # Calculate average "Value pesos total debts + interests" (crh04_2) ignoring missing values
        avg_debt = state_data['crh04_2'].dropna().mean()

        # Update result row
        result.loc[idx, 'household_count_with_year'] = count_with_year
        result.loc[idx, 'average_debt_interests'] = avg_debt

    return result