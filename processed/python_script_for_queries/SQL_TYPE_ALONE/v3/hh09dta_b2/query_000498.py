import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = tables['ii_in'].copy()
    n4 = n3[(n3['in02a10'] > 0)].copy()
    n5 = n4.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_crh'].copy()
    n7 = n6[(n6['crh02_1'].isin([1, 2]))].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['crh02_1'], as_index=False, dropna=True, sort=True).agg(hh_count=('folio', 'count'))
    n10 = tables['ii_vlh'].copy()
    n11 = pd.DataFrame({'avg_safety_global': [n10['vlh04'].count()]})
    if len(n11) != 1:
        raise ValueError('scalar_filter n12: scalar branch n11 must return exactly one row, got ' + str(len(n11)))
    n12_scalar = n11['avg_safety_global'].item()
    n12 = n9[n9['hh_count'] < n12_scalar].copy()

    return n12