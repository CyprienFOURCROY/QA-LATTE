import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 5 years HH: unemployment/failure com HHM" is "Yes" (se01c == 1)
    unemployed_households = df_se[df_se['se01c'] == 1.0]['folio'].unique()

    # Filter households where "Which type of institution HHM have savings: Do not have savings" is "Do not have savings" (crh01_1a == 1)
    no_savings_households = df_crh[df_crh['crh01_1a'] == 1.0]['folio'].unique()

    # Find intersection of these households
    target_households = set(unemployed_households) & set(no_savings_households)

    # Filter portad for these households and get state and age
    df_target = df_portad[df_portad['folio'].isin(target_households)][['folio', 'ent', 'edad']]

    # Group by state and calculate average age and count
    grouped = df_target.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()

    # Filter states with at least 50 households
    filtered = grouped[grouped['count'] >= 50]

    # Sort by average age descending and take top 5
    result = filtered.sort_values('avg_age', ascending=False).head(5)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'State',
        'avg_age': 'Average_Age_Interviewed',
        'count': 'Number_of_Households'
    })

    return result[['State', 'Average_Age_Interviewed', 'Number_of_Households']]