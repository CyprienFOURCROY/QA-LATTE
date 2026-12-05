import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Borrowed helped HH events" is "Borrowed"
    borrowed = df_se[df_se['se05_1a'] == 1]

    # Filter households where "HHM owns motor vehicle?" is "Yes"
    owns_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # Filter households where "People willing to help their neighbors?" is "Completely agree" or "Agree"
    willing_help = df_vlh[df_vlh['vlh01l'].isin([1, 2])]

    # Filter households where "HHM owns/shares non-ag business" is "Yes"
    owns_business = df_nna[df_nna['nna01'] == 1]

    # Merge all filtered dataframes on 'folio'
    merged = df_portad.merge(borrowed[['folio']], on='folio', how='inner') \
                     .merge(owns_motor_vehicle[['folio']], on='folio', how='inner') \
                     .merge(willing_help[['folio']], on='folio', how='inner') \
                     .merge(owns_business[['folio']], on='folio', how='inner')

    # Merge with nna to get nna02 values
    final = merged.merge(df_nna[['folio', 'nna02']], on='folio', how='left')

    # Calculate average nna02 over all these households (ignoring missing values)
    avg_all = final['nna02'].mean()

    # Group by 'ent' (state) and calculate average nna02 for each state
    state_avg = final.groupby('ent')['nna02'].mean().reset_index()

    # Filter states where average nna02 > overall average
    filtered_states = state_avg[state_avg['nna02'] > avg_all]

    # Sort by average nna02 descending and take top 5
    top_states = filtered_states.sort_values('nna02', ascending=False).head(5)

    # Return the result
    return top_states