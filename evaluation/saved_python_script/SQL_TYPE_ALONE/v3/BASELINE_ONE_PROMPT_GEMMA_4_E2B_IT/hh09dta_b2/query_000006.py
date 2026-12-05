import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Step 1: Filter ii_crh for households where "Last 12 months money owed credit/loans" (crh02_1) is "Value"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 'Value'].copy()

    # Step 2: Merge with ii_portad to get the State ('ent')
    df_merged = pd.merge(df_crh_filtered[['folio', 'crh02_2']], df_portad[['folio', 'ent']], on='folio', how='inner')

    # Step 3: Group by State ('ent') and calculate the average of 'crh02_2', ignoring missing values
    # We also calculate the count of non-missing values for each group.
    agg_df = df_merged.groupby('ent')['crh02_2'].agg(
        average_crh02_2='mean',
        count_crh02_2='count'
    ).reset_index()

    # Step 4: Filter results where the average is greater than 10000
    agg_df_filtered = agg_df[agg_df['average_crh02_2'] > 10000]

    # Step 5: Find the State with the highest average
    if agg_df_filtered.empty:
        return pd.DataFrame({"Message": ["No states found matching the criteria."]})

    result = agg_df_filtered.sort_values(by='average_crh02_2', ascending=False).iloc[0]

    # Prepare the final output DataFrame
    return pd.DataFrame({
        "State": [result['ent']],
        "Average Last 12 months money value in pesos owed credit/loans": [result['average_crh02_2']],
        "Number of households with recorded Last 12 months money value in pesos owed credit/loans": [result['count_crh02_2']]
    })