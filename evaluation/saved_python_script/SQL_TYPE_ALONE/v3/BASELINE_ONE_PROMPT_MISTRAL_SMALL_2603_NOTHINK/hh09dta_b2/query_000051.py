import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households with Result Interview = 20
    portad_filtered = df_portad[df_portad['rel'] == 20.0]

    # Merge with ii_inr to get dairy food production info
    merged_inr = pd.merge(portad_filtered, df_inr, on=['folio', 'ls'], how='inner')
    dairy_producers = merged_inr[merged_inr['inr02a'] == 1.0]

    # Merge with ii_ah to get living house ownership info
    merged_ah = pd.merge(dairy_producers, df_ah, on=['folio', 'ls'], how='inner')
    living_house_owners = merged_ah[merged_ah['ah03a'] == 1.0]

    # Group by state and calculate average age and count
    result = living_house_owners.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Sort by average age descending and filter states with at least 5 households
    result = result[result['count'] >= 5].sort_values('avg_age', ascending=False)

    # Get top 5 states
    top5 = result.head(5)

    # Return the required DataFrame
    return top5[['ent', 'avg_age', 'count']].rename(columns={
        'ent': 'State',
        'avg_age': 'Average Age Interviewed',
        'count': 'Number of Households'
    })