import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Filter households where HHM uses land for farming (su01 == 1)
    hh_farming = df_su[df_su['su01'] == 1.0]['folio'].unique()

    # Filter households that lost home due to natural disaster (se01d == 1)
    hh_natural_disaster = df_se[df_se['se01d'] == 1.0]['folio'].unique()

    # Get households that satisfy both conditions
    hh_both = set(hh_farming) & set(hh_natural_disaster)

    # Merge portad with the filtered households
    df_portad_filtered = df_portad[df_portad['folio'].isin(hh_both)]

    # Group by state and calculate average age and count
    result = df_portad_filtered.groupby('ent').agg(
        average_age=('edad', 'mean'),
        num_households=('folio', 'nunique')
    ).reset_index()

    # Calculate overall average age across all filtered households
    overall_avg_age = df_portad_filtered['edad'].mean()

    # Filter states with average age > overall average
    result_filtered = result[result['average_age'] > overall_avg_age]

    # Sort by average_age descending
    result_sorted = result_filtered.sort_values('average_age', ascending=False)

    return result_sorted