import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter ii_se for disease/accident/hospital = Yes (1)
    se_disease = df_se[df_se['se01b'] == 1.0]

    # Filter ii_su for Parcels/Owned Land = Yes (1)
    su_owned = df_su[df_su['su021'] == 1.0]

    # Merge ii_portad with ii_se on folio to get age for those with disease
    portad_se = pd.merge(df_portad, se_disease, on='folio', how='inner')
    portad_se = portad_se[portad_se['ls'] == '01']

    # Calculate average age for ls='01' with disease and su021=No
    su_not_owned = df_su[df_su['su021'] == 3.0]
    portad_se_not_owned = pd.merge(df_portad, se_disease, on='folio', how='inner')
    portad_se_not_owned = portad_se_not_owned[portad_se_not_owned['ls'] == '01']
    portad_se_not_owned = pd.merge(portad_se_not_owned, su_not_owned, on='folio', how='inner')
    avg_age = portad_se_not_owned['edad'].mean()

    # Now filter for the main query conditions
    portad_se_owned = pd.merge(df_portad, se_disease, on='folio', how='inner')
    portad_se_owned = portad_se_owned[portad_se_owned['ls'] == '01']
    portad_se_owned = pd.merge(portad_se_owned, su_owned, on='folio', how='inner')
    portad_se_owned = portad_se_owned[portad_se_owned['edad'] >= avg_age]

    result = portad_se_owned[['folio', 'edad', 'ent']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed', 'ent': 'State'})

    return result