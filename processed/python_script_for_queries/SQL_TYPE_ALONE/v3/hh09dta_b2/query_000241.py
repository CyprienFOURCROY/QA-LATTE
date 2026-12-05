import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_in'].copy()
    n3 = tables['ii_ah'].copy()
    n4 = n1.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4.rename(columns={'ls': 'ii_portad.ls'}).merge(n3.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = n5[(n5['ah03a'] == 1.0)].copy()
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_house_value=('ah04a_2', 'mean'), avg_govt_income=('in02a10', 'mean'), n_households=('folio', 'count'))
    n8 = n7[(n7['avg_house_value'] > 150000.0)].copy()
    n9 = n8.sort_values('avg_govt_income', ascending=False, kind='stable')
    n10 = n9.head(5)

    return n10