import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Filter households that feel "Very safe" (1) or "Safe" (2) at home
    safe_mask = df_vlh['vlh04'].isin([1, 2])
    df_safe = df_vlh[safe_mask]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (1)
    debt_mask = df_crh['crh02_1'] == 1
    df_debt = df_crh[debt_mask]

    # Merge the filtered datasets on folio
    merged = df_safe.merge(df_debt, on='folio', how='inner')
    merged = merged.merge(df_portad, on='folio', how='inner')

    # Group by State (ent) and calculate the average of "Value pesos total debts + interests" (crh04_2)
    # dropna() ensures missing values are ignored in the calculation
    avg_debts = merged.groupby('ent')['crh04_2'].mean().dropna()

    # Sort by average descending and select the top 5
    top_5 = avg_debts.sort_values(ascending=False).head(5)

    return pd.DataFrame({
        'State': top_5.index,
        'Average Total Debts + Interests': top_5.values
    })