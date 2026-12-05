import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20) & (n1['edad'] >= 18)].copy()
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = tables['ii_vlh'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n4[(n4['crh02_1'] == 1) & (n4['crh02_2'] > 0)].copy()
    n8 = pd.DataFrame({'avg_debt_oax': [n7['crh02_2'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_debt_oax'].item()
    n9 = n6[n6['crh02_2'] >= n9_scalar].copy()
    n10 = n9[(n9['vlh04'].isin([1, 2]))].copy()
    n11 = n10.groupby(['vlh04'], as_index=False, dropna=True, sort=True).agg(n_adults_above_avg_debt=('ls', 'count'))
    n12 = n11.sort_values('n_adults_above_avg_debt', ascending=False, kind='stable')

    return n12