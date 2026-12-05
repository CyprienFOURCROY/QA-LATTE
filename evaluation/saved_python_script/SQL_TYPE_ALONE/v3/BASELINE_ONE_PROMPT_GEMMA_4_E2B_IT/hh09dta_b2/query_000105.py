import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Step 1: Filter ii_nna for "Yes" (nna01 = 1)
    df_nna_yes = df_nna[df_nna['nna01'] == 1]

    # Step 2: Join ii_nna_yes with ii_crh
    df_merged = pd.merge(df_nna_yes, df_crh, on='folio', how='inner')

    # Step 3: Apply filtering conditions
    # Condition 1: "Total debts + interests" (crh04_1) is "Value" (1)
    # Condition 2: "Value pesos total debts + interests" (crh04_2) > 0
    df_filtered_crh = df_merged[
        (df_merged['crh04_1'] == 1) &
        (df_merged['crh04_2'] > 0)
    ].copy()

    # Step 4: Join the filtered result with ii_portad
    df_final = pd.merge(df_filtered_crh, df_portad, on='folio', how='inner')

    # Step 5: Apply filtering condition: "Age Interviewed" (edad) is at least 30
    df_final = df_final[df_final['edad'] >= 30]

    # Step 6: Group by "State" (ent) and calculate the average of "Value pesos total debts + interests" (crh04_2)
    avg_debt_by_state = df_final.groupby('ent')['crh04_2'].agg(
        average_debt='mean',
        count='count'
    ).reset_index()

    # Step 7: Sort the results and select the top 10
    top_10_states = avg_debt_by_state.sort_values(by='average_debt', ascending=False).head(10)

    # Step 8: Format the output
    result = top_10_states[['ent', 'average_debt']].rename(columns={'ent': 'State', 'average_debt': 'Average Value Pesos Total Debts + Interests'})

    return result