import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_vlh'].copy()
    n2 = n1[(n1['vlh08a'] == 1)].copy()
    n3 = pd.DataFrame({'avg_age_arrived_robbed': [n2['vlh03'].mean()]})
    n4 = tables['ii_vlh'].copy()
    n5 = n4[(n4['vlh04'].isin([3, 4]))].copy()
    if len(n3) != 1:
        raise ValueError('scalar_filter n6: scalar branch n3 must return exactly one row, got ' + str(len(n3)))
    n6_scalar = n3['avg_age_arrived_robbed'].item()
    n6 = n5[n5['vlh03'] < n6_scalar].copy()
    n7 = n6[['folio', 'vlh04', 'vlh03']].copy()

    return n7