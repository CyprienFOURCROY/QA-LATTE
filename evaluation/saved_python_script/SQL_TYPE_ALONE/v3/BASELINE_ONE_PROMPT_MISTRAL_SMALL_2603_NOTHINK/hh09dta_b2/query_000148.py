import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households where District persons using drugs in streets is "Yes" (1)
    drugs_streets_yes = df_vlh[df_vlh['vlh01c'] == 1.0]

    # Filter households where HHM owns/shares non-ag business is "Yes" (1)
    non_ag_business_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge these two conditions on 'folio'
    merged = pd.merge(drugs_streets_yes, non_ag_business_yes, on='folio', how='inner')

    # Merge with portad to get 'edad' and 'ent'
    merged = pd.merge(merged, df_portad, on='folio', how='inner')

    # Group by 'ent' (state) and calculate average 'edad' (age)
    avg_age_by_state = merged.groupby('ent')['edad'].mean().reset_index()

    # Calculate overall average age across all these households
    overall_avg_age = merged['edad'].mean()

    # Filter states where average age > overall average age
    filtered_states = avg_age_by_state[avg_age_by_state['edad'] > overall_avg_age]

    # Sort by average age descending
    result = filtered_states.sort_values('edad', ascending=False)

    return result