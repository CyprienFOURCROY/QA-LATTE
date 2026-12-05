import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter 1: HHM use a plot/land for showing/farming/vegetable is "Yes" (su01 == 1)
    mask_su = df_su['su01'] == 1.0

    # Filter 2: Last 5 years HH: lost viv/neg natural disaster is "Yes" (se01d == 1)
    mask_se = df_se['se01d'] == 1.0

    # Combine masks
    combined_mask = mask_su & mask_se

    # Apply combined mask to all tables to get the subset of households
    df_portad_sub = df_portad[combined_mask]
    df_nna_sub = df_nna[combined_mask]
    df_se_sub = df_se[combined_mask]
    df_su_sub = df_su[combined_mask]

    # Merge to get 'ent' (State) and 'nna02' (Last 12 months number non-ag business owned/shared)
    # We merge on 'folio'
    df_merged = df_portad_sub.merge(df_nna_sub, on='folio', how='inner')

    # Drop rows where nna02 is missing (NaN) as per instruction "ignoring missing values"
    # The instruction says "ignoring missing values" for the average calculation, 
    # but usually implies we only consider households with valid data for the metric.
    # However, strictly speaking, "ignoring missing values" in the average calculation 
    # means we calculate mean(nna02) where nna02 is not null.
    # If a household has no nna02 value, it contributes 0 to the count of households 
    # with >0 households? No, the question asks for "number of these households".
    # If a household has NaN for nna02, can we include it? 
    # "average ... of these households (ignoring missing values)" usually refers to the calculation of the mean.
    # But if the value is missing, we can't really say the household has a number of businesses.
    # Let's assume we filter out households with NaN in nna02 for the final count and average,
    # OR we calculate the mean ignoring NaNs but count all households?
    # Standard interpretation: Calculate mean of nna02 for the group, ignoring NaNs in the sum.
    # Count the number of households in the group (including those with NaN? or excluding?).
    # "number of these households" usually implies the size of the group satisfying the conditions.
    # However, if we can't compute a number for them, it's ambiguous.
    # Let's look at the phrasing: "average ... of these households (ignoring missing values)".
    # This strongly suggests the average is computed using only non-null values.
    # Does "number of these households" refer to the total count of households meeting the criteria,
    # or the count of households that have a non-null nna02?
    # Given the context of "Which 5 values ... occurring among these households", it implies we are looking at the distribution of states.
    # If a state has 10 households, and 2 have NaN nna02, the average is based on 8.
    # The "number of these households" likely refers to the count of households in that state that meet the initial criteria.
    # Let's proceed with: 
    # 1. Filter households by criteria.
    # 2. Group by State.
    # 3. Calculate average of nna02 (ignoring NaNs).
    # 4. Count the number of households in the group (total rows in the group, including NaNs? or non-NaN?).
    # Re-reading: "number of these households". "These households" refers to the ones defined by the criteria.
    # So it should be the total count of households in that state meeting the criteria.
    # But wait, if we can't calculate the average for a household with NaN, does it count towards the "number"?
    # Let's assume the count is the total number of households in that state meeting the criteria.
    # However, often in such benchmarks, "number of these households" in the context of a metric might imply the effective sample size.
    # Let's try to interpret "ignoring missing values" as applying to the average calculation only.
    # So: avg = mean(nna02, skipna=True). count = len(group).
    
    # Let's refine: "Which 5 values of "State" occurring among these households ... have the highest average ... of these households"
    # "These households" in the average part: "average ... of these households".
    # If a household has no nna02, it doesn't have a "number non-ag business". So it shouldn't be part of the average.
    # But should it be part of the "number of these households"?
    # If I ask "What is the average height of these students (ignoring missing values)? How many students are there?", 
    # I usually mean the total number of students.
    # But if the question is "How many students have a recorded height?", that's different.
    # Let's assume count = total households in the group.
    
    # Wait, if the average is calculated ignoring missing values, and the count is total households,
    # then a state with 100 households, 90 with data, avg is based on 90. Count is 100.
    # This seems consistent.
    
    # Let's execute the grouping.
    grouped = df_merged.groupby('ent', as_index=False).agg(
        avg_nna02=('nna02', 'mean'),
        count_households=('folio', 'count')
    )

    # Filter out states with 0 households (though groupby ensures count > 0 if group exists)
    # The question says "occurring among these households with more than 0 of these households".
    # This is redundant if we group by existing states.
    
    # Sort by avg_nna02 descending
    grouped = grouped.sort_values('avg_nna02', ascending=False)

    # Select top 5
    top_5 = grouped.head(5)

    # Rename columns to match expected output format? The question doesn't specify column names, 
    # but standard is usually the metric name and the count name.
    # Let's use descriptive names.
    # The question asks for: "Which 5 values of State", "that average", "and the number of these households".
    # So columns: 'State', 'average_nna02', 'count_households'
    
    # Ensure dtypes are correct
    top_5['State'] = top_5['ent'].astype(int)
    top_5['average_nna02'] = top_5['avg_nna02']
    top_5['count_households'] = top_5['count_households']

    # Reorder columns
    top_5 = top_5[['State', 'average_nna02', 'count_households']]

    return top_5