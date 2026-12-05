import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_ah'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['ah04e_1'] == 1.0)].copy()
    n5 = n4.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), n_respondents=('folio', 'count'))
    n6 = n5[(n5['n_respondents'] >= 50)].copy()
    n7 = n6.sort_values('avg_age', ascending=False, kind='stable')
    n8 = n7[['ent', 'avg_age', 'n_respondents']].copy()
    n9 = n8.head(10)

    return n9