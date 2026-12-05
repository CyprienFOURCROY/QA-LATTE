import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "How much money has the household paid in the last 12 months" is "Value"
    # This corresponds to crh03_1 == 1
    paid_value_mask = df_crh['crh03_1'] == 1.0
    df_paid = df_crh[paid_value_mask].copy()

    # Merge with portad to get state information
    df_merged = pd.merge(df_paid, df_portad, on='folio', how='left')

    # Group by state (ent) and calculate total paid and count
    grouped = df_merged.groupby('ent').agg(
        total_paid=('crh03_2', lambda x: np.nansum(x.fillna(0))),
        household_count=('folio', 'nunique')
    ).reset_index()

    # Filter states with total paid >= 50000
    filtered = grouped[grouped['total_paid'] >= 50000]

    # Sort by total_paid descending and take top 5
    top5 = filtered.sort_values('total_paid', ascending=False).head(5)

    # Return the result
    return top5[['ent', 'total_paid', 'household_count']].rename(columns={
        'ent': 'State',
        'total_paid': 'Total_Value_Pesos',
        'household_count': 'Number_of_Households'
    })