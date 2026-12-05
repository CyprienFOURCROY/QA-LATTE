import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['rel'] == 20.0)].copy()
    n4 = tables['ii_ah'].copy()
    n5 = n4[(n4['ah04f_2'] > 0)].copy()
    n6 = n5.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_wash_value=('ah04f_2', 'sum'))
    n7 = n2.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_in'].copy()
    n9 = n8[(n8['in02a10'] > 0)].copy()
    n10 = n7[n7['folio'].isin(n9['folio'])].copy()
    n11 = tables['ii_vlh'].copy()
    n12 = n10.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n13 = n12.sort_values('total_wash_value', ascending=False, kind='stable')
    n14 = n13.head(7)

    return n14