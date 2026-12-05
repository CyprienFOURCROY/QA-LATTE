import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # Filter households with "Amount received directly Other Government Program" > 0
    gov_prog_mask = df_in['in02a10'] > 0
    df_in_gov = df_in[gov_prog_mask]

    # Get average "Last 12 months money value in pesos owed credit/loans" for households with "Value" in crh02_1
    crh_mask = df_crh['crh02_1'] == 1
    avg_debt = df_crh.loc[crh_mask, 'crh02_2'].mean()

    # Filter households with "Last 12 months money owed credit/loans" = "Value" and debt > average
    debt_mask = (df_crh['crh02_1'] == 1) & (df_crh['crh02_2'] > avg_debt)
    df_crh_debt = df_crh[debt_mask]

    # Filter households with "Which type of institution HHM have savings: Do not have savings" = "Do not have savings"
    savings_mask = df_crh['crh01_1a'] == 1
    df_crh_savings = df_crh[savings_mask]

    # Merge to get households satisfying all conditions
    merged = df_in_gov.merge(df_crh_debt, on='folio', how='inner').merge(df_crh_savings, on='folio', how='inner')

    # Filter households with "Age Interviewed" > 18
    portad_mask = df_portad['edad'] > 18
    df_portad_adults = df_portad[portad_mask]

    # Merge with portad to get adult individuals
    merged_adults = merged.merge(df_portad_adults, on='folio', how='inner')

    # Count total number of households
    total_households = len(merged_adults['folio'].unique())

    # Count total number of interviewed persons across these households
    total_persons = len(merged_adults)

    result = pd.DataFrame({
        'total_households': [total_households],
        'total_persons': [total_persons]
    })

    return result