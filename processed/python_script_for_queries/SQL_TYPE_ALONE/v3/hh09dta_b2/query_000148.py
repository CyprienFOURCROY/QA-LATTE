import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_vlh'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_nna'].copy()
    n5 = n3.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['vlh01c'] == 1.0) & (n5['nna01'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_state=('edad', 'mean'))
    n8 = pd.DataFrame({'avg_age_global': [n6['edad'].mean()]})
    if len(n8) != 1:
        raise ValueError('scalar_filter n9: scalar branch n8 must return exactly one row, got ' + str(len(n8)))
    n9_scalar = n8['avg_age_global'].item()
    n9 = n7[n7['avg_age_state'] > n9_scalar].copy()
    n10 = n9.sort_values('avg_age_state', ascending=False, kind='stable')

    return n10