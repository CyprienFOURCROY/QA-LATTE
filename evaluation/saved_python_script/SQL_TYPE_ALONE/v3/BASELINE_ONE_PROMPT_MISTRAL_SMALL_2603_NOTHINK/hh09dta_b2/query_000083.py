import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]['folio'].unique()

    # Filter households with amount received directly from Other Government Program > 0
    inr_filter = df_in[df_in['folio'].isin(oaxaca_households)]
    inr_filter = inr_filter[inr_filter['in02a10'] > 0]['folio'].unique()

    # Filter households with unemployment/failure in last 5 years = Yes
    se_filter = df_se[df_se['folio'].isin(inr_filter)]
    se_filter = se_filter[se_filter['se01c'] == 1.0]['folio'].unique()

    # Filter households with Value electronic device = Yes
    ah_filter = df_ah[df_ah['folio'].isin(se_filter)]
    ah_filter = ah_filter[ah_filter['ah04e_1'] == 1.0]

    # Calculate average value of electronic device (ah04e_2)
    avg_value = ah_filter['ah04e_2'].mean()

    # Count total number of households
    total_households = len(ah_filter)

    return pd.DataFrame({
        "average_value_electronic_device": [avg_value],
        "total_households": [total_households]
    })