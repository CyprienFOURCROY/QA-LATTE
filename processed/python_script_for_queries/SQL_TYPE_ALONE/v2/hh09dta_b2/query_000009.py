import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_n_individual_rows=('ls', 'count'))
    n3 = tables['ii_inr'].copy()
    n4 = n3[['folio', 'inr04f']].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(crafts_qty_last_month=('inr04f', 'sum'))
    n6 = n2.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent', 'folio'], as_index=False, dropna=True, sort=True).agg(hh_crafts_qty=('crafts_qty_last_month', 'sum'))
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(max_hh_crafts_by_ent=('hh_crafts_qty', 'max'))
    n9 = n7[(n7['hh_crafts_qty'] > 0)].copy()
    n10 = pd.DataFrame({'global_avg_hh_crafts_qty': [n9['hh_crafts_qty'].mean()]})
    if len(n10) != 1:
        raise ValueError('scalar_filter n11: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n11_scalar = n10['global_avg_hh_crafts_qty'].item()
    n11 = n8[n8['max_hh_crafts_by_ent'] > n11_scalar].copy()
    n12 = n11.sort_values('max_hh_crafts_by_ent', ascending=False, kind='stable')

    return n12