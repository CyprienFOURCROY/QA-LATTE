import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_inr = tables["ii_inr"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_se to get unemployment information
    merged_se = pd.merge(oaxaca_households, df_se, on='folio', how='inner')
    unemployed_households = merged_se[merged_se['se01c'] == 1.0]

    # Merge with ii_inr to get dairy food production information
    merged_inr = pd.merge(unemployed_households, df_inr, on='folio', how='inner')
    target_households = merged_inr[merged_inr['inr02a'] == 1.0]

    # Calculate average age
    avg_age = target_households['edad'].mean()

    # Calculate total number of households
    total_households = len(target_households)

    # Calculate number of households with recorded "Borrowed helped HH events" (se05_1a == 1)
    borrowed_help = target_households[target_households['se05_1a'] == 1.0]
    total_borrowed = len(borrowed_help)

    result = pd.DataFrame({
        'average_age': [avg_age],
        'total_households': [total_households],
        'households_with_borrowed_help': [total_borrowed]
    })

    return result