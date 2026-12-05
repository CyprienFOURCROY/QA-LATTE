import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where 'crh02_1' (Last 12 months money owed credit/loans) is "Value" (1)
    # Note: The sample shows 'crh02_1' as 1.0 for the first row which corresponds to "Value"
    households_with_debt = df_crh[df_crh['crh02_1'] == 1.0]
    
    if households_with_debt.empty:
        return pd.DataFrame({"max_interviewed_persons": [0]})
    
    # Get the list of folios (household IDs) that have debt
    debt_folios = households_with_debt['folio'].unique()
    
    # Filter the portad table to only include individuals from these households
    # and where their 'crh02_1' is also "Value" (1.0)
    # We need to join portad with crh to check the individual's debt status
    # Since crh is at household level, we can broadcast the debt status to individuals
    # or filter portad by the folio list and then check if the household has debt.
    # The question asks for individuals whose "Last 12 months money owed credit/loans" is "Value".
    # This attribute is in the household table (crh), not individual table (portad).
    # So any individual in a household with debt satisfies the condition.
    
    # Let's re-read the question carefully:
    # "across households whose 'Last 12 months money owed credit/loans' is 'Value'"
    # -> Filter households where crh02_1 == 1.
    # "of the household's number of interviewed persons whose 'Last 12 months money owed credit/loans' is 'Value'"
    # -> Count individuals in those households. Since the debt status is a household attribute,
    #    all interviewed persons in these households satisfy the condition.
    
    # Filter portad to only include rows from the identified debt households
    relevant_portad = df_portad[df_portad['folio'].isin(debt_folios)]
    
    # Count the number of interviewed persons (rows) for each household
    counts = relevant_portad.groupby('folio').size()
    
    # Find the maximum count
    max_count = counts.max()
    
    return pd.DataFrame({"max_interviewed_persons": [max_count]})