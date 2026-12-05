import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Filter households by state
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Filter households by amount received directly Other Government Program
    other_program_households = df_in[df_in['in02a10'] > 0]

    # Filter households by unemployment/failure com HHM
    unemployment_households = df_se[df_se['se01c'] == 1]

    # Filter households by value electronic device
    electronic_device_households = df_ah[df_ah['ah03e'] == 1]

    # Merge the filtered households
    merged_households = pd.merge(oaxaca_households, other_program_households, on='folio', how='inner')
    merged_households = pd.merge(merged_households, unemployment_households, on='folio', how='inner')
    merged_households = pd.merge(merged_households, electronic_device_households, on='folio', how='inner')

    # Calculate the average value of electronic devices
    average_electronic_device = merged_households['ah04e_2'].mean()

    # Count the number of households
    num_households = len(merged_households)

    return pd.DataFrame({
        "average_electronic_device": [average_electronic_device],
        "num_households": [num_households]
    })