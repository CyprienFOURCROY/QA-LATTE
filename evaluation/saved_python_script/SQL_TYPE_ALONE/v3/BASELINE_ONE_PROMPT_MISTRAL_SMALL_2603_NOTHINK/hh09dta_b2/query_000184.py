import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1 in ii_crh table, but we need to join with ii_inr
    # However, the question asks about ii_inr table's "Last 12 months money owed credit/loans" which is not present in ii_inr
    # Looking at the schema, ii_inr doesn't have a column for money owed credit/loans
    # The column crh02_1 in ii_crh table has this information, but we need to join tables

    # Since the question mentions "Last 12 months money owed credit/loans" is "Value",
    # and this is in ii_crh table (crh02_1 == 1), we need to:
    # 1. Get households with crh02_1 == 1 from ii_crh
    # 2. Join with ii_portad to get edad and ent
    # 3. Calculate average edad by ent

    # However, the question says "Consider the households whose 'Last 12 months money owed credit/loans' is 'Value'"
    # This is in ii_crh table, not ii_inr

    # Let's proceed with this interpretation

    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]

    # Filter households with crh02_1 == 1 (Value for money owed credit/loans)
    households_with_debt = df_crh[df_crh["crh02_1"] == 1.0]["folio"].unique()

    # Filter portad for these households
    filtered_portad = df_portad[df_portad["folio"].isin(households_with_debt)]

    # Calculate average edad by ent
    avg_age_by_state = filtered_portad.groupby("ent")["edad"].mean().reset_index()

    # Get top 5 states by average age
    top_5_states = avg_age_by_state.nlargest(5, "edad")

    return top_5_states