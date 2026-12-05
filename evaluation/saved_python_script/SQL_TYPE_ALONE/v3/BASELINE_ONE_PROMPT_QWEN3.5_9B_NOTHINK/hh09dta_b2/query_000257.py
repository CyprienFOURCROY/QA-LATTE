import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    # Note: The sample shows nna01 as 2.0 for 'No' and 1.0 for 'Yes' based on metadata.
    # However, the sample data provided in the prompt shows:
    # '000010AP00': nna01: 2.0 (No)
    # '000010BP03': nna01: 1.0 (Yes)
    # '000020AP00': nna01: 2.0 (No)
    # So we filter for nna01 == 1.0
    df_nna_filtered = df_nna[df_nna['nna01'] == 1.0]

    # Filter households where HHM use a plot/land for showing/farming/vegetable is "Yes" (su01 == 1)
    # Metadata: su01: 1: Yes, 3: No
    df_su_filtered = df_su[df_su['su01'] == 1.0]

    # Calculate average "Expense in chemical fertilizer" (su231) over the filtered households
    # Ignoring missing values
    avg_fertilizer = df_su_filtered['su231'].mean()

    # Merge nna and su tables on folio to get both conditions and the fertilizer expense
    # We only need rows that are in both filtered sets
    df_combined = df_nna_filtered.merge(df_su_filtered, on='folio', how='inner')

    # Filter for those with Expense in chemical fertilizer > average
    df_result = df_combined[df_combined['su231'] > avg_fertilizer]

    # Sort by Expense in chemical fertilizer descending and take top 5
    df_top5 = df_result.sort_values(by='su231', ascending=False).head(5)

    # Select required columns: Household ID (folio), Last 12 months number non-ag business owned/shared (nna02), Expense in chemical fertilizer (su231)
    # Note: nna02 might be NaN if not applicable, but we include it as requested.
    result_df = df_top5[['folio', 'nna02', 'su231']]

    return result_df