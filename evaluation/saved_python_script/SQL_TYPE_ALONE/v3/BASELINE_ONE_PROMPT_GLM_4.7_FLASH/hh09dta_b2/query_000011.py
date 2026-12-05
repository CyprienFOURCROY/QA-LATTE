import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    inr = tables["ii_inr"]
    ah = tables["ii_ah"]

    # Filter 1: Last 12 months HHM produce/sell dairy food (inr02a == 1)
    df_dairy = inr[inr['inr02a'] == 1].copy()

    # Filter 2: Value living house (ah04a_1 == 1) and Value > 500000
    df_house_val = ah[ah['ah04a_1'] == 1].copy()
    df_house_val = df_house_val[df_house_val['ah04a_2'] > 500000]

    # Filter 3: Age Interviewed > 35
    df_age = portad[portad['edad'] > 35].copy()

    # Merge tables on folio
    df_merged = pd.merge(df_dairy, df_house_val, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_age, on='folio', how='inner')

    # Group by State (ent) and calculate aggregates
    # We need average age, max house value, and count of households
    grouped = df_merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        max_house_val=('ah04a_2', 'max'),
        count=('folio', 'count')
    ).reset_index()

    # Check condition: "at least 10 of these households have the highest average 'Age Interviewed'"
    # Find the state with the highest average age
    if not grouped.empty:
        top_state = grouped.loc[grouped['avg_age'].idxmax(), 'ent']
        top_state_count = grouped.loc[grouped['avg_age'].idxmax(), 'count']
        
        if top_state_count < 10:
            return pd.DataFrame(columns=['ent', 'avg_age', 'max_house_val', 'count'])
    else:
        return pd.DataFrame(columns=['ent', 'avg_age', 'max_house_val', 'count'])

    # Get top 5 states by average age
    top_5 = grouped.nlargest(5, 'avg_age')

    # Return the result with required columns
    return top_5[['ent', 'avg_age', 'max_house_val', 'count']]