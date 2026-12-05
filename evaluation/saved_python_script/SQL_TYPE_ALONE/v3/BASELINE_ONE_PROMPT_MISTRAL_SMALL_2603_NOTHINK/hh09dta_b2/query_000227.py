import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house is "Yes" (1)
    owns_house = df_ah[df_ah['ah03a'] == 1.0]

    # Filter households where HHM owns motor car is "Yes" (1)
    owns_car = df_ah[df_ah['ah03d1'] == 1.0]

    # Calculate average value of living house for households that own a motor car
    avg_value_living_house = owns_car['ah04a_2'].mean()

    # Filter households that own a house and have value greater than the average
    high_value_houses = owns_house[owns_house['ah04a_2'] > avg_value_living_house]

    # Merge with portad to get age information
    result = pd.merge(
        high_value_houses[['folio', 'ah04a_2']],
        df_portad[['folio', 'edad']],
        on='folio',
        how='inner'
    )

    # Sort by age descending and take top 9
    result = result.sort_values('edad', ascending=False).head(9)

    # Return only the required columns
    return result[['folio', 'edad']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed'})