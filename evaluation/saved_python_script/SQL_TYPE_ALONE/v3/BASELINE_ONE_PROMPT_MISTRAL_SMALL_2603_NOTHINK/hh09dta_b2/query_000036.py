import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Merge tables on 'folio'
    merged_df = pd.merge(df_portad, df_in, on='folio', how='inner')

    # Filter households where "Amount received directly Other Government Program" > 0
    filtered_df = merged_df[merged_df['in02a10'] > 0]

    # Group by 'ent' (State) and calculate average age and count
    grouped_df = filtered_df.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Filter groups where average age > 35
    result_df = grouped_df[grouped_df['avg_age'] > 35]

    # Sort by average age descending and take top 5
    result_df = result_df.sort_values('avg_age', ascending=False).head(5)

    # Select and rename columns for output
    result_df = result_df[['ent', 'avg_age', 'count']].rename(
        columns={'ent': 'State', 'avg_age': 'Average Age Interviewed', 'count': 'Number of Households'}
    )

    return result_df