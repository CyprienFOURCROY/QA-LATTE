import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house (ah03a == 1.0)
    owns_living_house = df_ah[df_ah['ah03a'] == 1.0]

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    owns_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Calculate average age of households that own motor vehicle
    avg_age_motor_vehicle = df_portad[df_portad['folio'].isin(owns_motor_vehicle['folio'])]['edad'].mean()

    # Filter households that own living house and have age > avg_age_motor_vehicle
    filtered_households = owns_living_house[owns_living_house['folio'].isin(
        df_portad[df_portad['edad'] > avg_age_motor_vehicle]['folio']
    )]

    # Get the top 10 households with highest age
    top_10 = filtered_households.merge(
        df_portad[['folio', 'edad']],
        on='folio',
        how='left'
    ).sort_values('edad', ascending=False).head(10)

    # Select and rename columns for output
    result = top_10[['folio', 'edad']].rename(columns={'folio': 'household_id', 'edad': 'age'})

    return result