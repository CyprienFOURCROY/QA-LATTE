import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_se'].copy()
    n2 = n1[(n1['se01b'] == 1)].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = pd.DataFrame({'avg_year_shock': [n4['vlh02_2'].mean()]})
    n6 = tables['ii_vlh'].copy()
    if len(n5) != 1:
        raise ValueError('scalar_filter n7: scalar branch n5 must return exactly one row, got ' + str(len(n5)))
    n7_scalar = n5['avg_year_shock'].item()
    n7 = n6[n6['vlh02_2'] > n7_scalar].copy()
    n8 = n7.sort_values('vlh02_2', ascending=False, kind='stable')
    n9 = n8.head(4)

    return n9