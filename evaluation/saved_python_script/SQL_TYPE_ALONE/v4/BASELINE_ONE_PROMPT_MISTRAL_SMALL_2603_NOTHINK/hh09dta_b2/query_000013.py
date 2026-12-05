import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    lost_viv_households = df_se[df_se['se01d'] == 1.0]['folio'].unique()

    # Merge with portad to get state information
    portad_filtered = df_portad[df_portad['folio'].isin(lost_viv_households)]
    portad_filtered = portad_filtered[['folio', 'ent']]

    # Merge with su to get total plots/pieces of land
    su_filtered = df_su[df_su['folio'].isin(lost_viv_households)]
    su_filtered = su_filtered[['folio', 'su03']].dropna(subset=['su03'])

    # Merge with nna to get number of non-ag businesses
    nna_filtered = df_nna[df_nna['folio'].isin(lost_viv_households)]
    nna_filtered = nna_filtered[['folio', 'nna02']].dropna(subset=['nna02'])

    # Merge all relevant data
    merged = portad_filtered.merge(su_filtered, on='folio', how='inner')
    merged = merged.merge(nna_filtered, on='folio', how='inner')

    # Group by state and calculate averages
    grouped = merged.groupby('ent').agg(
        avg_nna02=('nna02', 'mean'),
        avg_su03=('su03', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Filter states where average su03 > 1
    filtered = grouped[grouped['avg_su03'] > 1]

    # Sort by avg_nna02 descending and take top 5
    top5 = filtered.sort_values('avg_nna02', ascending=False).head(5)

    # Select and rename columns for output
    result = top5[['ent', 'avg_nna02', 'avg_su03']].rename(
        columns={'ent': 'State', 'avg_nna02': 'avg_nna02', 'avg_su03': 'avg_su03'}
    )

    return result