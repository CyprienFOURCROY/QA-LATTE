import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_su'].copy()
    n3 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = tables['ii_ah'].copy()
    n5 = n3.rename(columns={'ls': 'ii_portad.ls'}).merge(n4.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[['ent', 'folio', 'edad', 'su01', 'ah03a', 'ah04e_2']].copy()
    n7 = n6[(n6['su01'] == 1.0) & (n6['ah03a'] == 3.0) & (n6['edad'] >= 18.0)].copy()
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_device_value=('ah04e_2', 'mean'), record_count=('folio', 'count'))
    n9 = n8[(n8['record_count'] >= 10.0)].copy()
    n10 = n9.sort_values('avg_device_value', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11