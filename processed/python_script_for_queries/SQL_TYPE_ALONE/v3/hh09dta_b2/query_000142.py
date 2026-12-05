import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = n2.merge(n1, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ent'] == 20)].copy()
    n5 = pd.DataFrame({'avg_su231_oax': [n4['su231'].mean()]})
    n6 = tables['ii_su'].copy()
    n7 = n6[(n6['su01'] == 1)].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n8: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n8_scalar = n5['avg_su231_oax'].item()
    n8 = n7[n7['su231'] > n8_scalar].copy()
    n9 = n8.sort_values('su231', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10