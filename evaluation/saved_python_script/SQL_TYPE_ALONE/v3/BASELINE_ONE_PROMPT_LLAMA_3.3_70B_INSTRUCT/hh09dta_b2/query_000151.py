import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    merged_df = pd.merge(df_portad, df_vlh, on='folio')

    result_df = merged_df.groupby('ent')[['vlh18a']].agg(['count', 'mean']).reset_index()
    result_df = result_df.rename(columns={'ent': 'State', 'count': 'Number of Households', 'mean': 'Average Total Times Entered Rob House/Business/Parcel Since 2005'})

    result_df = result_df[result_df['Number of Households'] >= 5]
    result_df = result_df.sort_values(by='Average Total Times Entered Rob House/Business/Parcel Since 2005', ascending=False)

    return result_df[['State', 'Number of Households', 'Average Total Times Entered Rob House/Business/Parcel Since 2005']]