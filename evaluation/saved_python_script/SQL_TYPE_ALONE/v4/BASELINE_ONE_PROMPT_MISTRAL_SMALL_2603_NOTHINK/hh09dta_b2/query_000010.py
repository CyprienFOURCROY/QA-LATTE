import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Calculate average age of households that borrowed help
    borrowed_help = df_portad[df_portad['folio'].isin(df_inr[df_inr['se05_1a'] == 1]['folio'])]
    avg_age = borrowed_help['edad'].mean()

    # Filter households that produce/sell clothes in last 12 months and age > avg_age
    clothes_producers = df_inr[df_inr['inr02e'] == 1]
    filtered_households = df_portad[
        (df_portad['folio'].isin(clothes_producers['folio'])) &
        (df_portad['edad'] > avg_age)
    ]

    # Get the first 10 households in original order
    result = filtered_households.head(10)[['folio', 'edad', 'ent', 'rel']]
    result.columns = ['Household ID', 'Age Interviewed', 'State', 'Last 12 months HHM produce/sell clothes']

    return result