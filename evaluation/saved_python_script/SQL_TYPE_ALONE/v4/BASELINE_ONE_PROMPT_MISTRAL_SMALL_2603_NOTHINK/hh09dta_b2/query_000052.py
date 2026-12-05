import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]

    # Filter households where "Borrowed helped HH events" is "Borrowed" (se05_1a == 1)
    borrowed_households = df_se[df_se['se05_1a'] == 1]['folio'].unique()

    # Filter ii_in for these households and where "Last 12 months amount received life insurance?" is not missing
    df_in_filtered = df_in[df_in['folio'].isin(borrowed_households)]
    df_in_filtered = df_in_filtered[df_in_filtered['in01f_1'].notna()]

    # Group by "Last 12 months amount received life insurance?" (in01f_1) and count households
    grouped = df_in_filtered.groupby('in01f_1').size().reset_index(name='count')

    # Sort by count descending and take top 10
    top_10 = grouped.sort_values('count', ascending=False).head(10)

    # Merge with ii_crh to get "Value money paid in pesos last 12 months" (crh03_2)
    result = top_10.merge(df_crh, on='folio', how='left')

    # Calculate number of households with recorded crh03_2 and average crh03_2
    result['has_crh03_2'] = result['crh03_2'].notna()
    result['count_with_crh03_2'] = result.groupby('in01f_1')['has_crh03_2'].transform('sum')
    result['avg_crh03_2'] = result.groupby('in01f_1')['crh03_2'].transform('mean')

    # Select and format final columns
    final_result = result[['in01f_1', 'count', 'count_with_crh03_2', 'avg_crh03_2']].drop_duplicates()

    # Rename columns for clarity
    final_result.columns = ['Last_12_months_amount_received_life_insurance', 'Number_of_households', 'Number_with_recorded_crh03_2', 'Average_crh03_2']

    return final_result