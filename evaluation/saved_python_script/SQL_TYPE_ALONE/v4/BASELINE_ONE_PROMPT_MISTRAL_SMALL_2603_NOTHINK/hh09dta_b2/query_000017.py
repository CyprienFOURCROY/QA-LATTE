import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with ii_portad to get state information
    portad_nna = pd.merge(nna_yes, df_portad, on='folio', how='inner')

    # Filter households where # Total plots/pieces of land is at least 1
    su_land = df_su[df_su['su03'].notna() & (df_su['su03'] >= 1.0)]

    # Merge with portad_nna to get state and land info
    portad_nna_su = pd.merge(portad_nna, su_land, on='folio', how='inner')

    # Filter households where scholarship not progresa is "Value in pesos" (1)
    in_scholarship = df_in[df_in['in01b_1'] == 1.0]

    # Merge with portad_nna_su to get final filtered households
    final_hh = pd.merge(portad_nna_su, in_scholarship, on='folio', how='inner')

    # Group by state and calculate average # Total plots/pieces of land
    state_avg_land = final_hh.groupby('ent').agg(
        avg_land=('su03', 'mean'),
        count=('su03', 'size')
    ).reset_index()

    # Filter states where average # Total plots/pieces of land > 0
    state_avg_land = state_avg_land[state_avg_land['avg_land'] > 0]

    # Sort by average land descending and take top 10
    top_10_states = state_avg_land.sort_values('avg_land', ascending=False).head(10)

    # Select and rename columns for output
    result = top_10_states[['ent', 'avg_land', 'count']].rename(
        columns={'ent': 'State', 'avg_land': 'Average_Plots', 'count': 'Number_of_Households'}
    )

    return result