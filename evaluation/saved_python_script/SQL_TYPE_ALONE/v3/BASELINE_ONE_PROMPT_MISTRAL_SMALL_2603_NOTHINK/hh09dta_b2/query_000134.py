import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Merge the two tables on 'folio'
    merged = pd.merge(df_portad, df_crh, on='folio', how='inner')

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    filtered = merged[merged['crh02_1'] == 1.0]

    # Replace missing values with 0 in the amount column (crh02_2)
    filtered['crh02_2'] = filtered['crh02_2'].fillna(0)

    # Group by 'ent' (State) and find the maximum amount owed
    grouped = filtered.groupby('ent')['crh02_2'].max().reset_index()

    # Sort by the maximum amount in descending order and take top 5
    top5 = grouped.sort_values('crh02_2', ascending=False).head(5)

    return top5