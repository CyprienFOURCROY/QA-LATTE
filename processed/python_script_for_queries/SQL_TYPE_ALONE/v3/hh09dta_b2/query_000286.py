import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_in'].copy()
    n5 = n4[(n4['in01e_1'] == 1)].copy()
    n6 = n5[['folio']].copy()
    n7 = n3[n3['folio'].isin(n6['folio'])].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_electronic_value=('ah04e_2', 'mean'), n_households=('ah04e_2', 'count'))
    n9 = n8[(n8['avg_electronic_value'] > 500) & (n8['n_households'] >= 5)].copy()
    n10 = n9.sort_values('avg_electronic_value', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11