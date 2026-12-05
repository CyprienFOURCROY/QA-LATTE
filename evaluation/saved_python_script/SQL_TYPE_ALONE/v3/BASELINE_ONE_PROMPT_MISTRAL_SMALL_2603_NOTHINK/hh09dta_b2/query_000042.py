import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (1)
    crh_filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Calculate average "Value money paid in pesos last 12 months" for households that paid something
    paid_filtered = df_crh[df_crh['crh03_1'] == 1.0]
    avg_paid = paid_filtered['crh03_2'].mean()

    # Filter households with "Last 12 months money value in pesos owed credit/loans" > avg_paid
    high_debt = crh_filtered[crh_filtered['crh02_2'] > avg_paid]

    # Sort by "Last 12 months money value in pesos owed credit/loans" descending and take top 5
    top5 = high_debt.sort_values('crh02_2', ascending=False).head(5)

    # Prepare the result DataFrame
    result = pd.DataFrame({
        'Household ID': top5['folio'],
        'Last 12 months money owed credit/loans': top5['crh02_1'],
        'Last 12 months money value in pesos owed credit/loans': top5['crh02_2'],
        'How much money has the household paid in the last 12 months': top5['crh03_1'],
        'Value money paid in pesos last 12 months': top5['crh03_2']
    })

    return result