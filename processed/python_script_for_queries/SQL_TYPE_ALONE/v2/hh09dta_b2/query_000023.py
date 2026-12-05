import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03m'] == 1) & (n1['ah04m_1'] == 1)].copy()
    n3 = n2[['folio', 'ah04m_2']].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(poultry_value=('ah04m_2', 'max'))
    n5 = tables['ii_portad'].copy()
    n6 = n5.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(member_count=('edad', 'count'))
    n7 = n4.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = tables['ii_in'].copy()
    n9 = n8[(n8['in03a'] == 1)].copy()
    n10 = n9[['folio']].copy()
    n11 = n7[n7['folio'].isin(n10['folio'])].copy()
    n12 = pd.DataFrame({'avg_poultry_value_liconsa': [n11['poultry_value'].mean()]})
    if len(n12) != 1:
        raise ValueError('scalar_filter n13: scalar branch n12 must return exactly one row, got ' + str(len(n12)))
    n13_scalar = n12['avg_poultry_value_liconsa'].item()
    n13 = n7[n7['poultry_value'] > n13_scalar].copy()
    n14 = n13.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(hh_count_above_avg_liconsa=('folio', 'count'), mean_poultry_value_above_avg_liconsa=('poultry_value', 'mean'))
    n15 = n14.sort_values('mean_poultry_value_above_avg_liconsa', ascending=False, kind='stable')
    n16 = n15.head(10)

    return n16