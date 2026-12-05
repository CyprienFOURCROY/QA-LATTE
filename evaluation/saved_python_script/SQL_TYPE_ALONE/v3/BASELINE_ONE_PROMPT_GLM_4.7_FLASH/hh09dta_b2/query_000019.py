import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where HHM owns electronic device (ah03e == 1.0)
    # The sample data shows 1.0, and metadata indicates 1: Yes
    mask = df_ah['ah03e'] == 1.0
    df_filtered = df_ah[mask].copy()

    # Join with portad to get the State (ent) information
    # We only need folio and ent from portad
    df_merged = df_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Calculate the total value of electronic devices per household
    # We group by folio and ent to sum the values (ah04e_2)
    # Missing values (NaN) in ah04e_2 are naturally treated as 0 in the sum
    household_totals = df_merged.groupby(['folio', 'ent'])['ah04e_2'].sum().reset_index()

    # Calculate the average of these household totals for each state
    # This matches "average, across these households, of the household's total"
    state_avg = household_totals.groupby('ent')['ah04e_2'].mean().reset_index()
    state_avg.columns = ['ent', 'average_value']

    # Sort by average value in descending order
    state_avg = state_avg.sort_values(by='average_value', ascending=False)

    # Return the top 10 states
    return state_avg.head(10)