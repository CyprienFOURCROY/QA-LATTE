import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n4 = tables['ii_portad'].copy()
    n5 = n4[(n4['edad'] > 50)].copy()
    n6 = n5[['folio']].copy()
    n7 = n2[n2['folio'].isin(n6['folio'])].copy()
    n8 = tables['ii_ah'].copy()
    n9 = n8[(n8['ah03d'] == 1)].copy()
    n10 = n9[['folio']].copy()
    n11 = n7[n7['folio'].isin(n10['folio'])].copy()
    n12 = tables['ii_in'].copy()
    n13 = n12[n12['folio'].isin(n11['folio'])].copy()
    n14 = n13[(n13['in02a10'] > 0)].copy()
    n15 = n14.merge(n11, left_on='folio', right_on='folio', how='inner', sort=False)
    n16 = n15.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_gov_income=('in02a10', 'mean'), household_count=('folio', 'count'))
    n17 = n16.sort_values('avg_gov_income', ascending=False, kind='stable')

    return n17