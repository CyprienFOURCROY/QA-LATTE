import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]

    # Filter households with Result Interview = 20
    filtered = df_portad[df_portad['rel'] == 20.0]

    # Count households by state
    state_counts = filtered['ent'].value_counts()

    # Get top 5 states
    top_5_states = state_counts.head(5)

    # Create result DataFrame
    result = pd.DataFrame({
        'state': top_5_states.index,
        'count': top_5_states.values
    })

    return result