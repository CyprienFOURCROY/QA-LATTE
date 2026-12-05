import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Calculate average age for households where HHM owns bicycles (ah03c == 1)
    avg_age_bicycles = df_portad[df_portad['folio'].isin(
        df_ah[df_ah['ah03c'] == 1.0]['folio']
    )]['edad'].mean()

    # Filter households where:
    # 1. HHM owns/shares non-ag business (nna01 == 1)
    # 2. Last 12 months received Liconsa Milk (in03a == 1)
    # 3. Age Interviewed > average age for bicycle owners
    filtered = df_nna[
        (df_nna['nna01'] == 1.0) &
        (df_nna['folio'].isin(df_ah[df_ah['in03a'] == 1.0]['folio'])) &
        (df_nna['folio'].isin(df_portad[df_portad['edad'] > avg_age_bicycles]['folio']))
    ]

    # Merge with portad to get age information
    result = pd.merge(
        filtered,
        df_portad[['folio', 'edad']],
        on='folio',
        how='inner'
    )

    # Sort by age descending and take top 10
    result = result.sort_values('edad', ascending=False).head(10)

    # Return only the required columns
    return result[['folio', 'edad']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed'})