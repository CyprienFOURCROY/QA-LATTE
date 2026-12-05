import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_ah'].copy()
    n2 = n1[(n1['ah03d'] == 1.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(vehicle_hh=('folio', 'count'))
    n4 = n3[['folio']].copy()
    n5 = tables['ii_portad'].copy()
    n6 = n5.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), num_individuals=('ls', 'count'))
    n8 = n7.sort_values('avg_age', ascending=False, kind='stable')
    n9 = n8.head(5)

    return n9