import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_members=('folio', 'count'))
    n4 = tables['ii_crh'].copy()
    n5 = n4[n4['folio'].isin(n3['folio'])].copy()
    n6 = n5[(n5['crh02_1'] == 1) & (n5['crh04_2'] > 0)].copy()
    n7 = pd.DataFrame({'avg_total_debt_oax': [n6['crh04_2'].mean()]})
    if len(n7) != 1:
        raise ValueError('scalar_filter n8: scalar branch n7 must return exactly one row, got ' + str(len(n7)))
    n8_scalar = n7['avg_total_debt_oax'].item()
    n8 = n6[n6['crh04_2'] > n8_scalar].copy()
    n9 = n8[['folio', 'crh04_2']].copy()
    n10 = n9.sort_values('crh04_2', ascending=False, kind='stable')

    return n10