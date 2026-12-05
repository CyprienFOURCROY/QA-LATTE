import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # Based on schema, crh02_1 indicates the type, where 1 is "Value"
    # We also need to ensure we are looking at the household level.
    # The sample shows crh02_1 values like 1.0, 2.0.
    # Filter for crh02_1 == 1.0
    df_filtered = df_crh[df_crh['crh02_1'] == 1.0]
    
    # Merge with portad to get 'edad' and 'ent'
    # Note: The question asks about "households". The portad table has individuals.
    # However, the filtering condition is on the household level (crh02_1).
    # The question asks for "Age Interviewed" of these households.
    # This implies we should look at the individuals within these households.
    # "whose 'Age Interviewed' is at least 18" -> Filter individuals.
    # "average 'Age Interviewed' of these households" -> Average age of individuals in the household.
    
    # Merge
    df_merged = df_portad.merge(df_filtered[['folio']], on='folio', how='inner')
    
    # Filter individuals with age >= 18
    df_merged = df_merged[df_merged['edad'] >= 18]
    
    # Group by State ('ent') and calculate average age and count
    # 'ent' is the state code. We need to group by it.
    # The question asks for "Which 5 values of 'State'". It likely refers to the codes or names.
    # Given the output format usually expects the raw value or a mapped value, but the question
    # asks for "values of State". The schema gives codes. The metadata gives names.
    # Usually, in such benchmarks, if the column is numeric code, we return the code unless specified.
    # However, the question says "values of 'State'". Let's look at the sample.
    # Sample has 'ent': 20.0.
    # Let's assume we return the code 'ent'. If the question implies names, it would usually say "names".
    # But wait, "Which 5 values of 'State'... have the highest average".
    # Let's calculate stats per 'ent'.
    
    stats = df_merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('edad', 'count')
    ).reset_index()
    
    # Sort by average age descending
    stats = stats.sort_values('avg_age', ascending=False)
    
    # Select top 5
    top_5 = stats.head(5)
    
    # Reorder columns to match expected output format if any, but standard is usually [key, metric1, metric2]
    # The question asks: "Which 5 values... have the highest average... For each, also give that average, and the number..."
    # So columns should be: ent, avg_age, count
    
    return top_5