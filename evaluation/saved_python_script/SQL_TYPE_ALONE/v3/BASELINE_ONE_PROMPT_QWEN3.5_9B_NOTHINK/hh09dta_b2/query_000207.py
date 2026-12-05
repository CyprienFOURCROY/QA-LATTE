import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]

    # Filter for households that produce/sell dairy food (inr02a == 1)
    # Note: The sample shows 3.0 for 'No' and 3.0 for 'Yes' in the raw data, but the metadata says 1: Yes, 3: No.
    # However, looking at the sample provided in the prompt:
    # {'folio': '000010AP00', 'inr02a': 3.0, ...}
    # The metadata says: "Possible values: - 1: Yes - 3: No"
    # But the sample data has 3.0 for inr02a. Let's re-read carefully.
    # Sample: 'inr02a': 3.0. Metadata: 1: Yes, 3: No.
    # This implies the sample row '000010AP00' has 'No' for dairy.
    # The question asks for households where "Last 12 months HHM produce/sell dairy food" is "Yes".
    # So we need inr02a == 1.
    
    # Wait, let's look at the sample again.
    # Sample for ii_inr: 'inr02a': 3.0.
    # Metadata: 1: Yes, 3: No.
    # So 3.0 means No.
    # The question requires "Yes", so we filter for inr02a == 1.
    
    df_oaxaca_dairy = df_oaxaca.merge(df_inr, on='folio', how='inner')
    df_oaxaca_dairy_yes = df_oaxaca_dairy[df_oaxaca_dairy['inr02a'] == 1]

    # Filter for households that own a living house (ah03a == 1)
    df_oaxaca_dairy_house = df_oaxaca_dairy_yes.merge(df_ah, on='folio', how='inner')
    df_oaxaca_dairy_house_yes = df_oaxaca_dairy_house[df_oaxaca_dairy_house['ah03a'] == 1]

    # Calculate the average "Value living house" (ah04a_2) for this subset, ignoring missing values
    avg_value = df_oaxaca_dairy_house_yes['ah04a_2'].mean()

    # Filter the original Oaxaca dataset for those who own a living house
    df_oaxaca_house = df_oaxaca.merge(df_ah, on='folio', how='inner')
    df_oaxaca_house_yes = df_oaxaca_house[df_oaxaca_house['ah03a'] == 1]

    # Filter for those whose value is less than the average
    df_result = df_oaxaca_house_yes[df_oaxaca_house_yes['ah04a_2'] < avg_value]

    # Select required columns: Household ID (folio), Age Interviewed (edad), Value living house (ah04a_2)
    # Note: 'edad' is in ii_portad. 'folio' is in all. 'ah04a_2' is in ii_ah.
    # We need to ensure we have 'edad' from the merged dataframe.
    # The merge was done on 'folio'. 'edad' is in df_portad.
    # So df_oaxaca_house_yes should have 'edad'.
    
    result_df = df_result[['folio', 'edad', 'ah04a_2']]
    
    return result_df