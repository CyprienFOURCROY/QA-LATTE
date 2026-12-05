import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    vlh = tables["ii_vlh"]
    income = tables["ii_in"]

    # Filter conditions
    # Age > 40
    age_mask = portad['edad'] > 40
    # Feel safe at home? is "Unsafe" (Value 3)
    safety_mask = vlh['vlh04'] == 3
    # Amount received directly Other Government Program > 0
    income_mask = income['in02a10'] > 0

    # Filter the income table first
    df = income[income_mask].copy()

    # Merge with portad to apply age condition
    df = df.merge(portad[age_mask], on='folio', how='inner')

    # Merge with vlh to apply safety condition
    df = df.merge(vlh[safety_mask], on='folio', how='inner')

    # Calculate the average
    avg_amount = df['in02a10'].mean()

    # Return as DataFrame
    return pd.DataFrame({"average_amount": [avg_amount]})