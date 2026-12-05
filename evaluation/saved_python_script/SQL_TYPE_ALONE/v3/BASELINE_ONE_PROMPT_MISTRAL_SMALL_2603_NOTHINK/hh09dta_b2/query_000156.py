import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3.0, 4.0])]['folio'].unique()

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    liconsa_households = df_in[df_in['in03a'] == 1.0]['folio'].unique()

    # Find intersection of these households
    target_households = set(unsafe_households) & set(liconsa_households)

    # Merge with portad to get state information
    df_merged = pd.merge(
        pd.DataFrame({'folio': list(target_households)}),
        df_portad,
        on='folio',
        how='left'
    )

    # Count households by state
    state_counts = df_merged['ent'].value_counts().reset_index()
    state_counts.columns = ['State', 'Number of households']

    # Filter states with at least 100 households
    state_counts = state_counts[state_counts['Number of households'] >= 100]

    # Get top 5 states by number of households
    top_states = state_counts.nlargest(5, 'Number of households')

    # Add column for number of target households per state
    state_target_counts = df_merged['ent'].value_counts().reset_index()
    state_target_counts.columns = ['State', 'Number of target households']

    result = pd.merge(
        top_states,
        state_target_counts,
        on='State',
        how='left'
    )

    # Rename columns for clarity
    result = result.rename(columns={
        'Number of households': 'number_of_households',
        'Number of target households': 'number_of_target_households'
    })

    # Reorder columns
    result = result[['State', 'number_of_households', 'number_of_target_households']]

    return result