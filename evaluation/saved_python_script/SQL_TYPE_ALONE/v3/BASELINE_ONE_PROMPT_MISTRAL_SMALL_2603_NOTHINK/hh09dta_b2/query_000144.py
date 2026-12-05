import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    motor_vehicle_owners = df_ah[df_ah['ah03d'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(motor_vehicle_owners, df_portad, on='folio')

    # Merge with su to get seed expenses
    merged = pd.merge(merged, df_su, on='folio')

    # Calculate total expense in seeds (su234), treating NaN as 0
    merged['seed_expense'] = merged['su234'].fillna(0)

    # Group by state and calculate average seed expense
    result = merged.groupby('ent').agg(avg_seed_expense=('seed_expense', 'mean')).reset_index()

    # Sort by average seed expense descending and take top 10
    result = result.sort_values('avg_seed_expense', ascending=False).head(10)

    return result