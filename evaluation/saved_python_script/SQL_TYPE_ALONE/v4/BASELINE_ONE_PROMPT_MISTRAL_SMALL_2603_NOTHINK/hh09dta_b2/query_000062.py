import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Filter households where disease/accident/hospital occurred and flowers/med plants produced/sold
    condition_se = (df_se['se01b'] == 1)  # Last 5 years HH: disease/accident/hospital HHM?
    condition_inr = (df_inr['inr02h'] == 1)  # Last 12 months HHM produce/sell flowers/med plants

    # Get folio of households meeting both conditions
    valid_folios = df_se.loc[condition_se, 'folio'].unique()
    valid_folios_inr = df_inr.loc[condition_inr, 'folio'].unique()
    valid_folios_both = np.intersect1d(valid_folios, valid_folios_inr)

    # Compute average age for these households
    avg_age = df_portad[df_portad['folio'].isin(valid_folios_both)]['edad'].mean()

    # Filter households with age > average age
    result = df_portad[
        (df_portad['folio'].isin(valid_folios_both)) &
        (df_portad['edad'] > avg_age)
    ].head(100)

    # Merge with other tables to get required columns
    result = result.merge(
        df_se[['folio', 'se01b']],
        on='folio',
        how='left'
    ).merge(
        df_inr[['folio', 'inr02h']],
        on='folio',
        how='left'
    )

    # Select and rename columns
    result = result[['folio', 'edad', 'ent', 'se01b', 'inr02h']]
    result.columns = ['Household ID', 'Age Interviewed', 'State', 'Last 5 years HH: disease/accident/hospital HHM?', 'Last 12 months HHM produce/sell flowers/med plants']

    return result