import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter for Individual ID "01" (ls == '01')
    # Filter for "HHM owns living house?" == "Yes" (ah03a == 1.0)
    # Filter for "Last 12 months money owed credit/loans" == "Value" (crh02_1 == 1.0)
    
    # We need to join the tables on 'folio'
    # First, let's create the filtered views from each table
    
    # From ii_portad: filter ls == '01'
    df_portad_filtered = df_portad[df_portad['ls'] == '01'].copy()
    
    # From ii_ah: filter ah03a == 1.0 (Yes)
    # Note: The sample shows ah03a as 3.0 for No and 1.0 for Yes based on metadata "1: Yes, 3: No"
    # However, the sample data for '000010AP00' shows ah03a: 3.0. Let's re-read the metadata.
    # Metadata: "ah03a" means: HHM owns living house?. Possible values: 1: Yes, 3: No.
    # Sample for '000010AP00': ah03a: 3.0. This implies '000010AP00' does NOT own a living house.
    # We need to find rows where ah03a == 1.0.
    df_ah_filtered = tables["ii_ah"][tables["ii_ah"]["ah03a"] == 1.0].copy()
    
    # From ii_crh: filter crh02_1 == 1.0 (Value)
    # Metadata: "crh02_1" means: Last 12 months money owed credit/loans. Possible values: 1: Value, 2: Did not incur debts...
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1.0].copy()
    
    # Merge the three filtered dataframes on 'folio'
    # Start with portad
    merged = df_portad_filtered.merge(df_ah_filtered, on='folio', how='inner')
    merged = merged.merge(df_crh_filtered, on='folio', how='inner')
    
    # Now we have the households that satisfy all conditions.
    # We need to group by 'ent' (State) and calculate the average 'edad' (Age Interviewed) and count.
    
    result = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()
    
    # Sort by avg_age descending and take the top 5
    result = result.sort_values(by='avg_age', ascending=False).head(5)
    
    # Rename columns to match expected output format if necessary, but the question asks for "Which 5 values of State... and that average, and the number".
    # The columns 'ent' is the state code. The question asks for "values of State". The metadata gives codes.
    # Usually, returning the code is sufficient unless mapping is explicitly required to be in the output.
    # The example output format isn't strictly defined beyond "DataFrame".
    # Let's keep 'ent' as the state identifier.
    
    # Ensure column order: State, Average Age, Count
    result = result[['ent', 'avg_age', 'count']]
    
    return result