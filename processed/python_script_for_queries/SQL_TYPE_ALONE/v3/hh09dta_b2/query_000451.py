import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ls'] == '01')].copy()
    n3 = tables['ii_vlh'].copy()
    n4 = n3[(n3['vlh07b'] == 1.0)].copy()
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(n_households_with_bars=('folio', 'count'), avg_year_moved_in=('vlh02_2', 'mean'))
    n7 = n6[(n6['n_households_with_bars'] >= 50)].copy()
    n8 = n7.sort_values('n_households_with_bars', ascending=False, kind='stable')
    n9 = n8[['ent', 'n_households_with_bars', 'avg_year_moved_in']].copy()

    return n9