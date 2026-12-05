import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03f'] == 1.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(wash_value_max=('ah04f_2', 'max'))
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_portad'].copy()
    n7 = n6[(n6['ent'] == 20.0)].copy()
    n8 = n5[(n5['nna01'] == 2.0)].copy()
    n9 = n8[n8['folio'].isin(n7['folio'])].copy()
    n10 = pd.DataFrame({'avg_wash_value_no_biz_oax': [n9['wash_value_max'].mean()]})
    n11 = n5[(n5['nna01'] == 1.0)].copy()
    if len(n10) != 1:
        raise ValueError('scalar_filter n12: scalar branch n10 must return exactly one row, got ' + str(len(n10)))
    n12_scalar = n10['avg_wash_value_no_biz_oax'].item()
    n12 = n11[n11['wash_value_max'] > n12_scalar].copy()
    n13 = n12[n12['folio'].isin(n7['folio'])].copy()
    n14 = n13[['folio', 'wash_value_max']].copy()
    n15 = n14.sort_values('wash_value_max', ascending=False, kind='stable')
    n16 = n15.head(50)

    return n16