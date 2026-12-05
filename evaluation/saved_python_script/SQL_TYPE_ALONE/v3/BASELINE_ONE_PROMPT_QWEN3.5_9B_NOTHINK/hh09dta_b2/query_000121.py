import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Merge all tables on 'folio' and 'ls'
    df = df_portad.merge(df_ah, on=['folio', 'ls'], how='inner')
    df = df.merge(df_crh, on=['folio', 'ls'], how='inner')

    # Filter: "HHM owns motor vehicle?" is "Yes" (ah03d == 1)
    # AND "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1)
    mask_vehicle = df['ah03d'] == 1.0
    mask_debt_value = df['crh02_1'] == 1.0
    df_filtered = df[mask_vehicle & mask_debt_value].copy()

    # Calculate average debt value per state, ignoring missing values
    # 'ent' is the state column
    # 'crh02_2' is the debt value column
    avg_debt = df_filtered.groupby('ent')['crh02_2'].mean()

    # Filter states where average debt > 5000
    avg_debt_filtered = avg_debt[avg_debt > 5000.0]

    # Sort by average debt descending and take top 5
    top_5 = avg_debt_filtered.sort_values(ascending=False).head(5)

    # Prepare result DataFrame
    result = top_5.reset_index()
    result.columns = ['ent', 'average_debt']

    return result