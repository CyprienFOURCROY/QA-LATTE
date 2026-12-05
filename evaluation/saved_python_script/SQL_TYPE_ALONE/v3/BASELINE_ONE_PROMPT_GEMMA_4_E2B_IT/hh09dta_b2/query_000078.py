import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # 1. Merge the tables
    df = pd.merge(df_portad, df_in, on='folio', how='inner')

    # 2. Apply initial filtering conditions
    # Condition 1: "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    # Condition 2: "Last 12 months amount received scholarship not progresa?" is "Value in pesos" (in01b_1 == 1.0)
    # Condition 3: "Last 12 months money value in pesos owed credit/loans" is greater than 0 (crh02_2 > 0)
    
    filtered_df = df[
        (df['crh02_1'] == 1.0) &
        (df['in01b_1'] == 1.0) &
        (df['crh02_2'] > 0)
    ].copy()

    if filtered_df.empty:
        return pd.DataFrame()

    # 3. Apply secondary filtering: average "Age Interviewed" > 40
    avg_age_per_household = filtered_df.groupby('folio')['edad'].mean().reset_index()
    avg_age_per_household.rename(columns={'edad': 'avg_age'}, inplace=True)
    
    filtered_df = pd.merge(filtered_df, avg_age_per_household, on='folio')
    
    # Filter for households where the average age is greater than 40
    high_age_df = filtered_df[filtered_df['avg_age'] > 40]

    if high_age_df.empty:
        return pd.DataFrame()

    # 4. Aggregate results by State ('ent')
    results = high_age_df.groupby('ent').agg(
        total_value=('crh02_2', 'sum'),
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # 5. Sort and select the top 5 based on total_value
    results_sorted = results.sort_values(by='total_value', ascending=False)
    top_5 = results_sorted.head(5)

    # Prepare the final output
    output = top_5[['ent', 'total_value', 'average_age']]
    
    return output