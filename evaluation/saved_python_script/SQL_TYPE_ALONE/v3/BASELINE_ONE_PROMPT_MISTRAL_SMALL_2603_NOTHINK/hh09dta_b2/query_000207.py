import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_ah to get living house ownership and value
    merged_ah = pd.merge(oaxaca_households, df_ah, on=['folio', 'ls'], how='inner')
    living_house_yes = merged_ah[merged_ah['ah03a'] == 1.0]
    living_house_yes = living_house_yes.dropna(subset=['ah04a_2'])

    # Merge with ii_inr to get dairy food production/sale
    merged_inr = pd.merge(living_house_yes, df_inr, on='folio', how='inner')
    dairy_producers = merged_inr[merged_inr['inr02a'] == 1.0]

    # Calculate average value of living house for the specified group
    avg_value = dairy_producers['ah04a_2'].mean()

    # Filter households with value less than average
    result = dairy_producers[dairy_producers['ah04a_2'] < avg_value]

    # Select required columns
    result_df = result[['folio', 'edad', 'ah04a_2']].rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed', 'ah04a_2': 'Value living house'})

    return result_df