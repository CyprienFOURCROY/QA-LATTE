import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]

    # Merge all tables on 'folio' and 'ls'
    # Note: The sample data shows 'ls' is present in all tables.
    # We merge sequentially to build the full dataset.
    merged = df_portad.merge(df_ah, on=['folio', 'ls'], how='inner')
    merged = merged.merge(df_nna, on=['folio', 'ls'], how='inner')
    merged = merged.merge(df_inr, on=['folio', 'ls'], how='inner')

    # Filter households where "HHM owns/shares non-ag business" (nna01) is "Yes" (1)
    # and "Last 12 months HHM produce/sell dairy food" (inr02a) is "Yes" (1)
    # Note: The schema shows nna01 and inr02a are float32, with 1 for Yes.
    mask = (merged['nna01'] == 1.0) & (merged['inr02a'] == 1.0)
    filtered_df = merged[mask]

    if filtered_df.empty:
        return pd.DataFrame({"state": [], "avg_age": []})

    # Calculate average age for each state
    state_avg_age = filtered_df.groupby('ent')['edad'].mean().reset_index()
    state_avg_age.columns = ['state', 'avg_age']

    # Calculate the overall average age for the filtered set
    overall_avg_age = filtered_df['edad'].mean()

    # Filter states where average age is greater than the overall average age
    qualifying_states = state_avg_age[state_avg_age['avg_age'] > overall_avg_age]

    # Sort by average age descending and take top 10
    top_10 = qualifying_states.sort_values('avg_age', ascending=False).head(10)

    # Format the state codes to match the expected output format if necessary,
    # but the question asks for "values of State", which are the codes (e.g., 20).
    # The enrichment text maps codes to names, but the data contains codes.
    # We return the codes as they appear in the 'ent' column.

    return top_10