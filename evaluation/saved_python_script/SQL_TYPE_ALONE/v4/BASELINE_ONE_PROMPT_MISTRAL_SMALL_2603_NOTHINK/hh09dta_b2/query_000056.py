import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell egg" is "Yes" (inr02d == 1)
    egg_producers = df_inr[df_inr['inr02d'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(egg_producers, df_portad, on='folio', how='inner')

    # Filter for households with an answer recorded to "How much money has the household paid in the last 12 months"
    # This corresponds to crh03_1 not being NaN
    paid_debts = merged[merged['crh03_1'].notna()]

    # Group by state (ent) and count
    state_counts = paid_debts['ent'].value_counts().reset_index()
    state_counts.columns = ['state', 'count_paid_debts']

    # Get top 5 states
    top_5_states = state_counts.head(5)['state'].tolist()

    # Filter paid_debts to only include top 5 states
    paid_debts_top5 = paid_debts[paid_debts['ent'].isin(top_5_states)]

    # For each state in top 5, get:
    # 1. Number of households with answer recorded to "How much money has the household paid in the last 12 months" (already counted)
    # 2. Number of these households (same as above)
    # 3. Number of these households with an answer recorded to "Borrowed helped HH events" (se05_1a == 1)

    result = []
    for state in top_5_states:
        state_data = paid_debts_top5[paid_debts_top5['ent'] == state]
        count_paid = len(state_data)
        count_borrowed = (state_data['se05_1a'] == 1.0).sum()
        result.append({
            'state': state,
            'count_paid_debts': count_paid,
            'count_borrowed': count_borrowed
        })

    result_df = pd.DataFrame(result)
    return result_df