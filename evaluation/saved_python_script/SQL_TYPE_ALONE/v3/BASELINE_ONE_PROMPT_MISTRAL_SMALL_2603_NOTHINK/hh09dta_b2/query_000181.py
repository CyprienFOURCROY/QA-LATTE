import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    households_with_loans = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with portad to get age and state information
    merged = pd.merge(households_with_loans, df_portad, on='folio')

    # Group by state (ent) and calculate average age and count
    result = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()

    # Filter states with at least 10 households
    result = result[result['count'] >= 10]

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Rename columns to match expected output
    result = result.rename(columns={'ent': 'State', 'avg_age': 'average_age', 'count': 'num_households'})

    # Select only the required columns
    result = result[['State', 'average_age', 'num_households']]

    return result