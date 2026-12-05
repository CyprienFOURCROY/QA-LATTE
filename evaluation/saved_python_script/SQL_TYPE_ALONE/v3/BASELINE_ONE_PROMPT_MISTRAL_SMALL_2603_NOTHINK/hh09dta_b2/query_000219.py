import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge portad with in on 'folio'
    merged = pd.merge(df_portad, df_in, on='folio', how='inner')

    # Calculate total amount received directly from Other Government Program (in02a10)
    # Missing values count as 0
    merged['total_other_gov'] = merged['in02a10'].fillna(0)

    # Group by 'ent' (state) and calculate average and count
    grouped = merged.groupby('ent').agg(
        average_amount=('total_other_gov', 'mean'),
        num_households=('folio', 'nunique')
    ).reset_index()

    # Sort by average_amount descending and take top 5
    top5 = grouped.sort_values('average_amount', ascending=False).head(5)

    # Rename 'ent' to 'State' for clarity
    result = top5.rename(columns={'ent': 'State'})

    return result