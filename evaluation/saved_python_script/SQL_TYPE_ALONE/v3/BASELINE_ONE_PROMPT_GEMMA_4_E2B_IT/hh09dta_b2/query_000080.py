import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]

    # 1. Identify households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes" (se02da_1 = 1)
    se_lost_disaster = df_se[df_se['se02da_1'] == 1]['folio'].unique()

    # 2. Identify households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 = 1)
    crh_owed_credit = df_crh[df_crh['crh02_1'] == 1]['folio'].unique()

    # 3. Find the intersection of these two sets of household IDs
    common_folios = set(se_lost_disaster) & set(crh_owed_credit)

    # 4. Filter the portad table for these common households
    filtered_portad = df_portad[df_portad['folio'].isin(common_folios)]

    # 5. Calculate the required metrics
    if filtered_portad.empty:
        avg_age = np.nan
        count = 0
    else:
        avg_age = filtered_portad['edad'].mean()
        count = len(filtered_portad)

    return pd.DataFrame(
        {"average_age": [avg_age], "count": [count]}
    )