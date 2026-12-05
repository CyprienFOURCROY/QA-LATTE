import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Map 'Feel safe at home?' (vlh04) to boolean Unsafe/Very unsafe
    # 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe
    # We want 3 or 4.
    mask_unsafe = (df_vlh["vlh04"].isin([3, 4]))

    # Filter households where the respondent feels unsafe or very unsafe
    # Note: The question asks to compute the average over households for which the answer is Unsafe/Very unsafe.
    # It implies we look at the household level. Since vlh04 is per individual (implied by 'ls' in portad),
    # but the question asks for "households", we assume if ANY member of the household reports feeling unsafe,
    # or perhaps we aggregate at household level. However, the sample data shows one row per individual.
    # The prompt says "computed over all households for which the answer... is Unsafe...".
    # This phrasing suggests we identify households where the condition holds.
    # Given the data structure (one row per individual), we first need to group by folio.
    # But wait, the condition "Feel safe at home?" is likely a household-level perception or we treat the household
    # as having that attribute if any member says so? Or maybe the dataset has one row per household in vlh?
    # Looking at the sample: '000010AP00' appears in portad, su, inr, crh, vlh.
    # In vlh sample, there is only one row per folio in the snippet provided?
    # Actually, the sample for vlh shows 3 rows with different folios.
    # Let's assume the dataset might have multiple individuals per household in vlh, or just one.
    # If multiple, how do we define "the answer"? Usually, in such benchmarks, if it's not specified,
    # we might assume the household has a single record or we take the mode/first.
    # However, looking at the schema, 'ls' is in portad but not in vlh. This suggests vlh might be household level?
    # But portad has 'ls' (Individual ID). vlh does not have 'ls'. This strongly suggests vlh is household level.
    # If vlh is household level, then each folio appears once in vlh.
    # Let's verify with the sample: folio '000010AP00' is in portad (ls='02'), su, inr, crh, vlh.
    # In vlh sample, '000010AP00' appears once.
    # So, we can assume vlh is household level.
    
    # Filter households where vlh04 is 3 or 4
    df_vlh_unsafe = df_vlh[df_vlh["vlh04"].isin([3, 4])]
    
    # Extract the credit value for these households
    # Column: "Last 12 months money value in pesos owed credit/loans" -> crh02_2
    # We need to join with crh to get crh02_2
    # Since vlh and crh are both household level (same folio), we can merge.
    
    # Merge vlh_unsafe with crh on folio
    df_merged = df_vlh_unsafe.merge(tables["ii_crh"], on="folio", how="inner")
    
    # Extract the column
    credit_values = df_merged["crh02_2"]
    
    # Ignore missing values for average calculation
    avg_credit = credit_values.dropna().mean()
    
    # If no valid values, return empty or handle gracefully? The problem implies there are some.
    if pd.isna(avg_credit):
        return pd.DataFrame(columns=["Household ID", "Last 12 months money value in pesos owed credit/loans", "Feel safe at home?"])

    # Filter households where credit > avg
    # Also need to ensure the household was in the "unsafe" set (already done by merging)
    # And we need to handle missing credit values in the final filter (they won't be > avg)
    result_df = df_merged[df_merged["crh02_2"] > avg_credit]
    
    # Select required columns
    # "Household ID" -> folio
    # "Last 12 months money value in pesos owed credit/loans" -> crh02_2
    # "Feel safe at home?" -> vlh04 (we should probably map the value or keep as is? 
    # The question asks for the value. Let's keep the numeric code or map it?
    # "give ... 'Feel safe at home?'" usually implies the value or the label.
    # Given the schema, it's numeric. Let's provide the numeric value as stored, or maybe the label?
    # The instruction says "Use ONLY columns present in the schema". So we use 'vlh04'.
    # But to be helpful, maybe map it? No, strict adherence to schema columns usually means returning the column name.
    # However, the question asks to "give" the value. Returning the column 'vlh04' is safe.
    # Let's rename for clarity in the output columns as requested:
    # "Household ID", "Last 12 months money value in pesos owed credit/loans", "Feel safe at home?"
    
    output_cols = ["folio", "crh02_2", "vlh04"]
    result_df = result_df[output_cols]
    result_df.columns = ["Household ID", "Last 12 months money value in pesos owed credit/loans", "Feel safe at home?"]
    
    return result_df