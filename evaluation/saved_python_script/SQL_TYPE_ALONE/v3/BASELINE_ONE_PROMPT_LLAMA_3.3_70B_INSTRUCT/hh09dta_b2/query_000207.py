import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Filter households that produce/sell dairy food
    dairy_producers = df_in[df_in['inr02a'] == 1]

    # Merge the two dataframes on 'folio'
    oaxaca_dairy_producers = pd.merge(oaxaca_households, dairy_producers, on='folio')

    # Filter households that own a living house
    house_owners = df_ah[df_ah['ah03a'] == 1]

    # Merge the two dataframes on 'folio'
    oaxaca_dairy_house_owners = pd.merge(oaxaca_dairy_producers, house_owners, on='folio')

    # Compute the average value of living houses
    avg_value = oaxaca_dairy_house_owners['ah04a_2'].mean()

    # Filter households with value less than average
    result = oaxaca_dairy_house_owners[oaxaca_dairy_house_owners['ah04a_2'] < avg_value]

    # Select the required columns
    result = result[['folio', 'edad', 'ah04a_2']]

    return result