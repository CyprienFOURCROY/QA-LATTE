import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]

    # Calculate the average age of households in Oaxaca
    avg_age_oaxaca = oaxaca_households["edad"].mean()

    # Merge with nna table to check if they own/share non-ag business
    merged_df = oaxaca_households.merge(df_nna, on="folio")

    # Filter households that own/share non-ag business
    non_ag_business_households = merged_df[merged_df["nna01"] == 1]

    # Merge with crh table to check if they have money owed in credit/loans
    merged_df = non_ag_business_households.merge(df_crh, on="folio")

    # Filter households that have money owed in credit/loans
    credit_loans_households = merged_df[merged_df["crh02_1"] == 1]

    # Sort households by age in descending order
    sorted_households = credit_loans_households.sort_values(by="edad", ascending=False)

    # Select the top 5 households with highest age
    top_5_households = sorted_households.head(5)

    # Create result dataframe
    result = top_5_households[["folio", "edad"]]
    
    return result