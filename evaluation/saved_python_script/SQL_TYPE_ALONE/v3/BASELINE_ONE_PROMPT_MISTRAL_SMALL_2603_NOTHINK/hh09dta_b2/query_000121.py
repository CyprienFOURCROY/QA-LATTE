import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    owns_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(owns_vehicle, df_portad, on=['folio', 'ls'])

    # Filter for households with "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    has_debt = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with the previous result
    final_merged = pd.merge(merged, has_debt, on=['folio', 'ls'])

    # Group by state and calculate average debt value
    grouped = final_merged.groupby('ent').agg(
        avg_debt=('crh02_2', lambda x: x[x.notna()].mean())
    ).reset_index()

    # Filter states with average debt > 5000
    filtered = grouped[grouped['avg_debt'] > 5000]

    # Sort by average debt descending and take top 5
    top5 = filtered.sort_values('avg_debt', ascending=False).head(5)

    # Return the result
    return top5[['ent', 'avg_debt']]