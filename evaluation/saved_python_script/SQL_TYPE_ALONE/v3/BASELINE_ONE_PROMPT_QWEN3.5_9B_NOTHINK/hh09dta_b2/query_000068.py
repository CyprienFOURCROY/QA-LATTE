import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]

    # 1. Calculate the average "Last 12 months money value in pesos owed credit/loans"
    # Condition: "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    # Ignore missing values.
    mask_debt_value = df_crh["crh02_1"] == 1.0
    avg_debt = df_crh.loc[mask_debt_value, "crh02_2"].mean()

    # 2. Define the complex filter conditions for households
    # a. "Amount received directly Other Government Program" (in02a10) > 0
    # b. "Last 12 months money owed credit/loans" (crh02_1) == "Value" (1)
    # c. "Which type of institution HHM have savings: Do not have savings" (crh01_1a) == "Do not have savings" (1)
    # d. "Last 12 months money value in pesos owed credit/loans" (crh02_2) > avg_debt
    # e. "Age Interviewed" (edad) > 18

    # Join tables on 'folio'
    # First join portad and in
    df_join1 = df_portad.merge(df_in, on="folio", how="inner")
    
    # Then join with crh
    df_final = df_join1.merge(df_crh, on="folio", how="inner")

    # Apply filters
    # Note: 'ls' in portad is Individual ID. We need to count individuals per household.
    # The question asks for:
    # 1. Total number of households meeting criteria.
    # 2. Total number of interviewed persons (ls) within those households meeting criteria.
    
    # Filter for households
    mask_hh = (
        (df_final["in02a10"] > 0) &
        (df_final["crh02_1"] == 1.0) &
        (df_final["crh01_1a"] == 1.0) &
        (df_final["crh02_2"] > avg_debt) &
        (df_final["edad"] > 18)
    )

    # Get unique households meeting the criteria
    households_meeting_criteria = df_final.loc[mask_hh, "folio"].unique()
    num_households = len(households_meeting_criteria)

    # Filter individuals (rows in portad) belonging to these households
    # We need to ensure the individual also meets the age > 18 and other conditions?
    # The phrasing "whose ... Age Interviewed is greater than 18" applies to the household selection.
    # However, the second part asks for "number of interviewed persons whose [same list of conditions]".
    # Since the conditions include "Age Interviewed > 18", we must filter individuals by this as well.
    # The other conditions (debt, savings, gov program) are household-level attributes.
    # So an individual counts if their household meets the criteria AND the individual is > 18.
    
    # Create a set of valid folios for quick lookup
    valid_folios_set = set(households_meeting_criteria)

    # Filter individuals
    mask_ind = (
        df_final["folio"].isin(valid_folios_set) &
        (df_final["edad"] > 18)
    )
    
    # Count individuals
    num_individuals = mask_ind.sum()

    # Return result
    return pd.DataFrame({
        "total_households": [num_households],
        "total_interviewed_persons": [num_individuals]
    })