import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes" (se01c == 1)
    se_filtered = df_se[df_se['se01c'] == 1.0]

    # Calculate average age of interviewed people in these households
    avg_age = df_portad[df_portad['folio'].isin(se_filtered['folio'])]['edad'].mean()

    # Filter households meeting all conditions:
    # 1. "Last 5 years HH: unemployment/failure com HHM" is "No" (se01c == 3)
    # 2. "HHM use a plot/land for showing/farming/vegetable" is "Yes" (su01 == 1)
    # 3. "HHM owns domestic appliance?" is "Yes" (ah03g == 1)
    # 4. Age Interviewed > average age (computed over households where se01c == 1)
    filtered_households = df_portad[
        (df_portad['folio'].isin(df_se[df_se['se01c'] == 3.0]['folio'])) &
        (df_portad['folio'].isin(df_su[df_su['su01'] == 1.0]['folio'])) &
        (df_portad['folio'].isin(df_ah[df_ah['ah03g'] == 1.0]['folio'])) &
        (df_portad['edad'] > avg_age)
    ]

    # Sort by age descending and take top 10
    top_10 = filtered_households.sort_values('edad', ascending=False).head(10)

    # Merge with relevant tables to get all required information
    result = top_10.merge(
        df_su[['folio', 'su01']],
        on='folio',
        how='left'
    ).merge(
        df_ah[['folio', 'ah03g']],
        on='folio',
        how='left'
    ).merge(
        df_se[['folio', 'se01c']],
        on='folio',
        how='left'
    )

    # Select and rename columns as requested
    result = result[['folio', 'edad', 'su01', 'ah03g', 'se01c']].rename(columns={
        'folio': 'Household ID',
        'edad': 'Age Interviewed',
        'su01': 'HHM use a plot/land for showing/farming/vegetable',
        'ah03g': 'HHM owns domestic appliance?',
        'se01c': 'Last 5 years HH: unemployment/failure com HHM'
    })

    # Map numeric values to descriptive text
    result['HHM use a plot/land for showing/farming/vegetable'] = result['HHM use a plot/land for showing/farming/vegetable'].map({1.0: 'Yes', 3.0: 'No'})
    result['HHM owns domestic appliance?'] = result['HHM owns domestic appliance?'].map({1.0: 'Yes', 3.0: 'No'})
    result['Last 5 years HH: unemployment/failure com HHM'] = result['Last 5 years HH: unemployment/failure com HHM'].map({1.0: 'Yes', 3.0: 'No'})

    return result