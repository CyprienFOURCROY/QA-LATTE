import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = pd.DataFrame({'global_avg_age': [n1['edad'].mean()]})
    n3 = tables['ii_se'].copy()
    n4 = n3[(n3['se01d'] == 1.0)].copy()
    n5 = n1[n1['folio'].isin(n4['folio'])].copy()
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(state_avg_age_disaster=('edad', 'mean'), n_individuals=('folio', 'count'))
    if len(n2) != 1:
        raise ValueError('scalar_filter n7: scalar branch n2 must return exactly one row, got ' + str(len(n2)))
    n7_scalar = n2['global_avg_age'].item()
    n7 = n6[n6['state_avg_age_disaster'] > n7_scalar].copy()
    n8 = n7.sort_values('state_avg_age_disaster', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9