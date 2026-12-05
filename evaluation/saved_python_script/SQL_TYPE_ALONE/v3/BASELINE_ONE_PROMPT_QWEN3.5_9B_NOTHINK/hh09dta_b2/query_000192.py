import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_se, on='folio', how='inner')
    df = df.merge(df_su, on='folio', how='inner')

    # Filter for "Parcels/Owned Land" == "Yes" (su021 == 1)
    # Filter for "Last 5 years HH: disease/accident/hospital HHM?" == "Yes" (se01b == 1)
    # Filter for "Individual ID" == "01" (ls == '01')
    df_filtered = df[
        (df['su021'] == 1) &
        (df['se01b'] == 1) &
        (df['ls'] == '01')
    ].copy()

    # Calculate the average age for the comparison group:
    # "Individual ID" == "01" AND "Last 5 years HH: disease/accident/hospital HHM?" == "Yes" AND "Parcels/Owned Land" == "No"
    df_comparison = df[
        (df['su021'] == 3) &
        (df['se01b'] == 1) &
        (df['ls'] == '01')
    ]

    avg_age_comparison = df_comparison['edad'].mean()

    # Filter the main filtered set for Age >= avg_age_comparison
    result_df = df_filtered[df_filtered['edad'] >= avg_age_comparison]

    # Select required columns: Household ID (folio), Age Interviewed (edad), State (ent)
    result_df = result_df[['folio', 'edad', 'ent']]

    return result_df