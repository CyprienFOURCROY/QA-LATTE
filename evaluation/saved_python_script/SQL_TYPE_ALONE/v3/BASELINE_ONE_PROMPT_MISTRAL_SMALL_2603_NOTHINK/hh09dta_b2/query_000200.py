import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # This corresponds to se01d == 1.0
    lost_viv_households = df_se[df_se['se01d'] == 1.0]['folio'].unique()

    # Filter portad for these households
    portad_filtered = df_portad[df_portad['folio'].isin(lost_viv_households)]

    # Calculate average age over all households
    avg_age_all = portad_filtered['edad'].mean()

    # Filter households with average age > overall average
    portad_filtered_high_age = portad_filtered[portad_filtered['edad'] > avg_age_all]

    # Group by state (ent) and calculate average age and count
    result = portad_filtered_high_age.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Rename 'ent' to 'State' for output
    result = result.rename(columns={'ent': 'State', 'avg_age': 'average_age', 'count': 'number_of_households'})

    return result