import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_inr'].copy()
    n2 = n1[(n1['inr02j'] == 1)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(n_prod_members=('folio', 'count'))
    n4 = n3[['folio']].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(n_members=('ls', 'count'))
    n7 = n6[n6['folio'].isin(n4['folio'])].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_qualifying_households=('folio', 'count'))
    n9 = n8[(n8['n_qualifying_households'] >= 5)].copy()
    n10 = pd.DataFrame({'avg_state_qualifying_households': [n8['n_qualifying_households'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['avg_state_qualifying_households'].item()
    n11 = n9[n9['n_qualifying_households'] > n11_scalar].copy()
    n12 = n11.sort_values('n_qualifying_households', ascending=False, kind='stable')

    return n12