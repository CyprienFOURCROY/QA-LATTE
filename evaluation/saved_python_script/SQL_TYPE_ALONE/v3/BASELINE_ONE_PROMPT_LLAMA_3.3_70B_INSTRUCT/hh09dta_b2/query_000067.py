import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]

    # Filter households whose "Borrowed helped HH events" is "Borrowed"
    df_se_filtered = df_se[df_se['se05_1a'] == 1]

    # Merge with ii_portad to get "Age Interviewed"
    df_merged = pd.merge(df_se_filtered, df_portad, on='folio')

    # Compute average "Age Interviewed"
    avg_age = df_merged['edad'].mean()

    # Filter households whose "Age Interviewed" is greater than the average
    df_portad_filtered = df_portad[df_portad['edad'] > avg_age]

    # Count the number of households for each "State"
    state_counts = df_portad_filtered['ent'].value_counts().head(5)

    # Create a DataFrame with the results
    result_df = pd.DataFrame({'State': state_counts.index, 'Count': state_counts.values})

    return result_df