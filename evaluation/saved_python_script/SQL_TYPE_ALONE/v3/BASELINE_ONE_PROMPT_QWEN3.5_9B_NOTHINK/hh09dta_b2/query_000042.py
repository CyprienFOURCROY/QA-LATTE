import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Step 1: Calculate the average "Value money paid in pesos last 12 months"
    # Condition: "How much money has the household paid in the last 12 months" (crh03_1) is "Value" (1)
    # Ignore missing values.
    mask_paid_value = df_crh['crh03_1'] == 1.0
    avg_paid_value = df_crh.loc[mask_paid_value, 'crh03_2'].mean()

    # Step 2: Filter households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    # AND "Last 12 months money value in pesos owed credit/loans" (crh02_2) > avg_paid_value
    mask_owed_value = df_crh['crh02_1'] == 1.0
    mask_owed_amount = df_crh['crh02_2'] > avg_paid_value
    mask_combined = mask_owed_value & mask_owed_amount

    # Step 3: Select the top 5 households based on "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # Sort descending by crh02_2 and take the first 5
    top_5 = df_crh.loc[mask_combined].sort_values('crh02_2', ascending=False).head(5)

    # Step 4: Select and rename the required columns
    # "Household ID" -> folio
    # "Last 12 months money owed credit/loans" -> crh02_1
    # "Last 12 months money value in pesos owed credit/loans" -> crh02_2
    # "How much money has the household paid in the last 12 months" -> crh03_1
    # "Value money paid in pesos last 12 months" -> crh03_2
    result = top_5[['folio', 'crh02_1', 'crh02_2', 'crh03_1', 'crh03_2']].copy()
    result.columns = ['Household ID', 'Last 12 months money owed credit/loans', 'Last 12 months money value in pesos owed credit/loans', 'How much money has the household paid in the last 12 months', 'Value money paid in pesos last 12 months']

    return result