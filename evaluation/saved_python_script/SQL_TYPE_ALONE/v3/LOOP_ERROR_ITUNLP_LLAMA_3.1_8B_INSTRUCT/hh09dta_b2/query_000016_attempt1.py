import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_yes = df_nna[df_nna["nna01"] == 1]

    # Merge the filtered households with the "ii_in" table
    df_merge = pd.merge(df_nna_yes, df_in, on="folio")

    # Filter households whose "State" is not missing
    df_merge = df_merge.dropna(subset=["ent"])

    # Group by "State" and calculate the total "Amount received directly Other Government Program" (missing values count as 0)
    # and the number of households
    df_group = df_merge.groupby("ent")[
        ["in02a10_1", "in02a10_2"]
    ].apply(
        lambda x: pd.Series(
            {
                "total_amount": x["in02a10_1"].fillna(0).astype(int).add(
                    x["in02a10_2"].fillna(0).astype(int)
                ),
                "num_households": x.shape[0],
            }
        )
    )

    # Filter households whose total "Amount received directly Other Government Program" is at least 10000
    df_filter = df_group[df_group["total_amount"] >= 10000]

    # Sort the result by the total "Amount received directly Other Government Program" in descending order
    df_sort = df_filter.sort_values(by="total_amount", ascending=False)

    return df_sort