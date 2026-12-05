import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households based on conditions
    # 1. Age Interviewed >= 18
    df_portad = df_portad[df_portad['edad'] >= 18]

    # 2. Value electronic device? == Yes (1.0) AND Value electronic device > 0
    df_ah = df_ah[(df_ah['ah04e_1'] == 1.0) & (df_ah['ah04e_2'] > 0)]

    # 3. Total times entered rob house/business/parcel since 2005 == 0
    df_vlh = df_vlh[df_vlh['vlh18a'] == 0]

    # Merge tables on 'folio'
    df = df_portad.merge(df_ah, on='folio', how='inner')
    df = df.merge(df_vlh, on='folio', how='inner')

    # Calculate overall average of 'Value electronic device' (ah04e_2)
    overall_avg = df['ah04e_2'].mean()

    # Group by State (ent)
    state_stats = df.groupby('ent').agg(
        avg_value=('ah04e_2', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Filter states where average value is greater than overall average
    state_stats = state_stats[state_stats['avg_value'] > overall_avg]

    # Sort by average value descending and take top 10
    result = state_stats.sort_values('avg_value', ascending=False).head(10)

    # Rename columns for clarity
    result = result.rename(columns={'avg_value': 'average_value', 'count': 'number_of_households'})

    return result