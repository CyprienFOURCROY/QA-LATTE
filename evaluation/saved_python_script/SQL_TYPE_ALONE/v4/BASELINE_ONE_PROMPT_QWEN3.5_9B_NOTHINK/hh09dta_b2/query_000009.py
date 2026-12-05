import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_su, on='folio', how='inner')
    df = df.merge(df_se, on='folio', how='inner')

    # Filter for "# Total plots/pieces of land" (su03) >= 1
    # Note: su03 is float32, might contain NaN. We treat non-NaN as the value.
    df = df[df['su03'].notna()]
    df = df[df['su03'] >= 1]

    # Filter for "Whose diseased?" (se03ba_1) == "The respondent"
    # The metadata says se03ba_1 values are 1: The respondent, etc.
    # We need to check if the value is 1.
    df = df[df['se03ba_1'] == 1]

    # Group by 'ent' (State)
    # Calculate average of su03 and count of households per state
    result = df.groupby('ent').agg(
        avg_plots=('su03', 'mean'),
        count_households=('folio', 'count')
    ).reset_index()

    # Filter for states with at least 5 households
    result = result[result['count_households'] >= 5]

    # Sort by average plots descending and take top 10
    result = result.sort_values(by='avg_plots', ascending=False).head(10)

    # Select and rename columns for the final output
    final_df = result[['ent', 'avg_plots', 'count_households']].copy()
    final_df.columns = ['State', 'average_total_plots', 'number_of_households']

    return final_df