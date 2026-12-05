import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Filter households where Individual ID is "01"
    df_portad_filtered = df_portad[df_portad['ls'] == '01']

    # Merge with se table to get households that lost home due to natural disaster
    merged_se = pd.merge(df_portad_filtered, df_se, on='folio', how='inner')
    lost_home = merged_se[merged_se['se01d'] == 1.0]

    # Merge with nna table to get households that own/share non-ag business
    merged_nna = pd.merge(lost_home, df_nna, on='folio', how='inner')
    result = merged_nna[merged_nna['nna01'] == 1.0]

    # Group by state to get counts and average age
    grouped = result.groupby('ent').agg(
        count=('folio', 'size'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Sort by count descending and get top 5 states
    top5 = grouped.sort_values('count', ascending=False).head(5)

    # Return the required DataFrame
    return top5[['ent', 'count', 'avg_age']].rename(columns={'ent': 'State', 'count': 'Number of Households', 'avg_age': 'Average Age Interviewed'})