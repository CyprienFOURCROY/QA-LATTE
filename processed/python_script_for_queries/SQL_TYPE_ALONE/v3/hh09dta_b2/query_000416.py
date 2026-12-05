import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah03d'] == 3)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age_no_vehicle=('edad', 'mean'), n_individuals_no_vehicle=('folio', 'count'))
    n6 = n5[(n5['avg_age_no_vehicle'] > 35)].copy()
    n7 = n6.sort_values('avg_age_no_vehicle', ascending=False, kind='stable')
    n8 = n7[['ent', 'avg_age_no_vehicle', 'n_individuals_no_vehicle']].copy()
    n9 = n8.head(5)

    return n9