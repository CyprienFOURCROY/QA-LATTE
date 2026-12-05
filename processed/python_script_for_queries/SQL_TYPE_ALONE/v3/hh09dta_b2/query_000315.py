import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio', 'ent'], as_index=False, dropna=True, sort=True).agg(max_age=('edad', 'max'), avg_age=('edad', 'mean'))
    n3 = n2[(n2['max_age'] > 60)].copy()
    n4 = tables['ii_vlh'].copy()
    n5 = n4.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(hh_robberies=('vlh18', 'max'))
    n6 = n3.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_robberies=('hh_robberies', 'mean'), overall_avg_age=('avg_age', 'mean'), n_households=('folio', 'count'))
    n8 = n7.sort_values('avg_robberies', ascending=False, kind='stable')
    n9 = n8.head(3)

    return n9