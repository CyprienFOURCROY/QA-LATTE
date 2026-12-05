import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    disaster_households = df_se[df_se['se01d'] == 1]

    # Merge the two dataframes
    merged_households = pd.merge(oaxaca_households, disaster_households, on='folio')

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    value_households = df_inr[df_inr['crh02_1'] == 1]

    # Merge the two dataframes
    final_households = pd.merge(merged_households, value_households, on='folio')

    # Calculate the average "Last 12 months money value in pesos owed credit/loans"
    average_value = final_households['crh02_2'].mean()

    # Calculate the total number of these households
    total_households = len(final_households)

    return pd.DataFrame({
        "average_value": [average_value],
        "total_households": [total_households]
    })