import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Borrowed helped HH events" is "Borrowed"
    filtered_df = df_in[df_in["se05_1a"] == 1]

    # Compute average "Age Interviewed" over these households
    avg_age = np.mean(filtered_df["edad"])

    # Filter households whose "Age Interviewed" is greater than the average
    filtered_df = df_portad[df_portad["edad"] > avg_age]

    # Merge with the filtered households from ii_in
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Group by "State" and count the number of households
    grouped_df = merged_df.groupby("ent").size().reset_index(name="count")

    # Sort by count in descending order and select the top 5
    top_5_df = grouped_df.sort_values("count", ascending=False).head(5)

    return top_5_df