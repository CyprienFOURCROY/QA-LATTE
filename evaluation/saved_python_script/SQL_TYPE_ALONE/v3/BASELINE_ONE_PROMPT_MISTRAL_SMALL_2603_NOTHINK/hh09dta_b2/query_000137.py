import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]

    # Filter households where HHM owns living house is Yes (1)
    owns_house = df_ah[df_ah['ah03a'] == 1.0]

    # Filter households where HHM produce/sell dairy food is Yes (1)
    produce_dairy = df_inr[df_inr['inr02a'] == 1.0]

    # Merge these two datasets on folio
    merged = pd.merge(owns_house, produce_dairy, on='folio')

    # Filter for households where Value living house is available (ah04a_1 == 1.0)
    value_house_yes = merged[merged['ah04a_1'] == 1.0]

    # Calculate average value of living house for these households
    avg_value = value_house_yes['ah04a_2'].mean()

    # Filter households where Value living house >= average
    result = value_house_yes[value_house_yes['ah04a_2'] >= avg_value]

    # Select required columns and rename for output
    output = result[['folio', 'ah03a', 'ah04a_2']].rename(columns={
        'folio': 'Household ID',
        'ah03a': 'HHM owns living house?',
        'ah04a_2': 'Value living house'
    })

    return output