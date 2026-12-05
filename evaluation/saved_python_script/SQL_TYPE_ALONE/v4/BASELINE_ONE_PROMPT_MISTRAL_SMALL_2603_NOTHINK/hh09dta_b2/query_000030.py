import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Calculate average age across all households
    avg_age_all = df_portad['edad'].mean()

    # Filter households where HHM owns other assets (ah03n == 1)
    owns_other_assets = df_ah[df_ah['ah03n'] == 1.0]

    # Filter households where they know someone robbed in last 12 months (vlh10a == 1)
    knows_robbed_last_year = df_vlh[df_vlh['vlh10a'] == 1.0]

    # Merge these two conditions on folio
    merged = pd.merge(owns_other_assets, knows_robbed_last_year, on='folio')

    # Merge with portad to get age and state
    merged = pd.merge(merged, df_portad, on='folio')

    # Filter for age > average age
    filtered = merged[merged['edad'] > avg_age_all]

    # Group by state and calculate average age and count
    result = filtered.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # Sort by average_age descending
    result = result.sort_values('average_age', ascending=False)

    return result