import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households whose "State" is "Jalisco"
    df_portad_jalisco = df_portad[df_portad['ent'] == 14]

    # Filter households whose "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    df_crh_no_savings = df_crh[df_crh['crh01_1a'] == 1]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Do not have debts"
    df_crh_no_debts = df_crh[df_crh['crh03_1'] == 2]

    # Merge the filtered dataframes
    df_jalisco_no_savings_no_debts = pd.merge(df_portad_jalisco, df_crh_no_savings, on='folio')
    df_jalisco_no_savings_no_debts = pd.merge(df_jalisco_no_savings_no_debts, df_crh_no_debts, on='folio')

    # Filter households whose "HHM owns motor car?" is recorded
    df_ah_motor_car = df_ah[df_ah['ah03d1'] == 1]

    # Merge the dataframes
    df_jalisco_no_savings_no_debts_motor_car = pd.merge(df_jalisco_no_savings_no_debts, df_ah_motor_car, on='folio')

    # Group by 'folio' and count the number of records
    df_grouped = df_jalisco_no_savings_no_debts_motor_car.groupby('folio').size().reset_index(name='count')

    # Sort the dataframe by 'count' in descending order
    df_sorted = df_grouped.sort_values(by='count', ascending=False)

    return df_sorted