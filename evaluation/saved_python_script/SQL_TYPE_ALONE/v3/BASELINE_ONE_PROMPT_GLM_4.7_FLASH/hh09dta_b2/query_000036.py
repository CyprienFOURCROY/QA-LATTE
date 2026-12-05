import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Merge ii_portad and ii_in on folio to link household data with income data
    df = pd.merge(tables['ii_portad'], tables['ii_in'], on='folio')

    # Filter households where "Amount received directly Other Government Program" > 0
    df = df[df['in02a10'] > 0]

    # Calculate the average age of individuals within each household
    household_avg_age = df.groupby('folio')['edad'].mean().reset_index(name='household_avg_age')

    # Filter households where the average age is greater than 35
    filtered_households = household_avg_age[household_avg_age['household_avg_age'] > 35]

    # Join back to the main dataframe to retrieve the State (ent) and individual ages
    # We need the original 'edad' column for the final average calculation
    filtered_households = filtered_households.merge(
        df[['folio', 'ent', 'edad']], 
        on='folio', 
        how='left'
    )

    # Group by State (ent) to calculate the average age and count of households
    # We use 'folio' for count to ensure we count households, not individuals
    result = filtered_households.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Sort by average age in descending order and select the top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    # Rename the 'ent' column to 'State' for clarity
    result = result.rename(columns={'ent': 'State'})

    return result