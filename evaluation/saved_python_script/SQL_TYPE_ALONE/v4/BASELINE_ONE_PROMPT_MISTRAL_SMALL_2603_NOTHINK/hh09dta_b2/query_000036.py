import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households where HHM owns financial assets/afores (ah03h == 1)
    households_with_financial_assets = df_ah[df_ah['ah03h'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(households_with_financial_assets, df_portad, on='folio', how='inner')

    # Merge with crh to get credit/loan information
    merged = pd.merge(merged, df_crh, on='folio', how='inner')

    # Filter rows where crh02_1 is 1 (has recorded value) and crh02_2 is not NaN
    merged = merged[(merged['crh02_1'] == 1.0) & (~merged['crh02_2'].isna())]

    # Group by state (ent) and calculate required statistics
    grouped = merged.groupby('ent').agg(
        avg_loan_value=('crh02_2', 'mean'),
        count_households=('folio', 'size'),
        count_years_lived=('vlh02_1', lambda x: (~x.isna()).sum()),
        count_loan_recorded=('crh02_2', 'size')
    ).reset_index()

    # Sort by average loan value descending and take top 5
    top5 = grouped.sort_values('avg_loan_value', ascending=False).head(5)

    # Rename columns for output
    result = top5.rename(columns={
        'ent': 'State',
        'avg_loan_value': 'Average Loan Value (pesos)',
        'count_households': 'Number of Households',
        'count_years_lived': 'Number with Years Lived Recorded',
        'count_loan_recorded': 'Number with Loan Recorded'
    })

    return result