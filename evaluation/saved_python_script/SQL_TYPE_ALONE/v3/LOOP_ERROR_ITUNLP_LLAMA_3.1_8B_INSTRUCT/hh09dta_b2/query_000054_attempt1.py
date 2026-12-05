import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Age Interviewed" is greater than 60
    filtered_df = df_portad[df_portad["edad"] > 60]

    # Merge the filtered households with the ii_in table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Group by "State" and calculate the average of "in02a10_1" (missing values count as 0)
    result_df = merged_df.groupby("ent")["in02a10_1"].transform(lambda x: np.mean(x.fillna(0)))

    # Return the result as a one-row DataFrame
    return pd.DataFrame({"average_other_government_program": [result_df.mean()]})