import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_se'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = tables['ii_nna'].copy()
    n5 = n2[(n2['se03ba_1'] == 1.0)].copy()
    n6 = n1.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8[(n8['nna02'] >= 1.0)].copy()
    n10 = n9.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_wash_machine_value=('ah04f_2', 'mean'), household_count=('folio', 'count'))
    n11 = n10[(n10['avg_wash_machine_value'] > 5000.0)].copy()
    n12 = n11.sort_values('avg_wash_machine_value', ascending=False, kind='stable')
    n13 = n12[['ent', 'avg_wash_machine_value', 'household_count']].copy()
    n14 = n13.head(5)

    return n14