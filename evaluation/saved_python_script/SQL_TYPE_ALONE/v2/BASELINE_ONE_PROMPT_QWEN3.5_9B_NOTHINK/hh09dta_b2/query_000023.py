import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Map 'ls' in portad to 'ls' in ah and in for joining
    # The sample shows 'ls' is consistent across tables for the same row (folio)
    # We join on 'folio'

    # Step 1: Filter households where "HHM owns poultry?" is "Yes"
    # Column: ah03m. Values: 1 (Yes), 3 (No). We treat 1 as Yes.
    # Note: The sample shows float32, so 1.0 is Yes.
    mask_owns_poultry = df_ah['ah03m'] == 1.0
    df_ah_poultry = df_ah[mask_owns_poultry]

    # Step 2: Filter households where "Value poultry?" is "Yes"
    # Column: ah04m_2. Values: 1 (Yes), 8 (DK). We treat 1 as Yes.
    # Note: The question asks for households where the answer is "Yes".
    # In the enriched metadata, ah04m_1 is the Yes/No flag and ah04m_2 is the value.
    # However, looking at the sample for ah04m_1: it is nan for some rows.
    # Let's re-read the metadata carefully.
    # ah04m_1: Value poultry? Possible values: 1: Yes, 8: DK.
    # ah04m_2: Value poultry.
    # The condition "Value poultry?" is "Yes" implies ah04m_1 == 1.
    mask_value_poultry_yes = df_ah_poultry['ah04m_1'] == 1.0
    df_ah_poultry_val = df_ah_poultry[mask_value_poultry_yes]

    # Step 3: Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    # Column: in03a. Values: 1 (Yes), 3 (No), 8 (DK).
    mask_liconsa_yes = df_in['in03a'] == 1.0
    df_in_liconsa = df_in[mask_liconsa_yes]

    # Merge the two filtered datasets on 'folio' to get the intersection
    # We need households that satisfy ALL three conditions.
    # First, merge ah_poultry_val with in_liconsa
    df_merged = df_ah_poultry_val.merge(df_in_liconsa, on='folio', how='inner')

    # If no households match, return empty result
    if df_merged.empty:
        return pd.DataFrame({"State": [], "avg_value_poultry": [], "count": []})

    # Step 4: Compute the average "Value poultry" (ah04m_2) over this specific subset
    # "Value poultry" is ah04m_2.
    # We ignore missing values (NaN).
    avg_value_poultry_threshold = df_merged['ah04m_2'].mean()

    # Step 5: Filter the merged dataset to keep only households where ah04m_2 > avg_value_poultry_threshold
    df_final = df_merged[df_merged['ah04m_2'] > avg_value_poultry_threshold]

    # Step 6: Join with df_portad to get the 'ent' (State) column
    # df_portad has 'ent' and 'folio'.
    df_result = df_final.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Step 7: Group by 'ent' (State) and calculate average 'ah04m_2' and count
    # The question asks for "Which 10 values of 'State' ... have the highest average 'Value poultry'"
    # So we group by 'ent' and compute mean of 'ah04m_2' and count of rows.
    agg_df = df_result.groupby('ent').agg(
        avg_value_poultry=('ah04m_2', 'mean'),
        count=('ah04m_2', 'count')
    ).reset_index()

    # Sort by average value poultry descending and take top 10
    top_10 = agg_df.sort_values(by='avg_value_poultry', ascending=False).head(10)

    # Rename 'ent' to 'State' for clarity in output, though the question asks for values of State
    # The output format isn't strictly defined beyond returning a DataFrame, but standard practice is clear column names.
    # Let's map the state code to the name if possible, or just return the code.
    # The question asks "Which 10 values of 'State'". Usually, this implies the label or the code.
    # Given the schema has 'ent' as float32 with codes, and the metadata lists codes -> names.
    # I will return the code as the value of State, as that is the column name in the table.
    # If the user expects names, they would need a mapping function, but I must use only columns present.
    # I will return the code.

    # Re-checking the question: "Which 10 values of 'State' ... have the highest average..."
    # It asks for the values. I will return the 'ent' column.
    
    # Ensure column names are descriptive
    top_10 = top_10.rename(columns={'ent': 'State'})

    return top_10