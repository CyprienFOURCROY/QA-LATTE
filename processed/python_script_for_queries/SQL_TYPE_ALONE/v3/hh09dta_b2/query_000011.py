import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_inr'].copy()
    n3 = n1.rename(columns={'ls': 'ii_portad.ls'}).merge(n2.rename(columns={'ls': 'ii_inr.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n4 = n3[(n3['inr02a'] == 1.0)].copy()
    n5 = tables['ii_ah'].copy()
    n6 = n4.merge(n5.rename(columns={'ls': 'ii_ah.ls'}), left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_age=('edad', 'mean'), max_house_value=('ah04a_2', 'max'), n_households=('folio', 'count'))
    n8 = n7[(n7['max_house_value'] > 500000.0) & (n7['avg_age'] > 35.0) & (n7['n_households'] >= 10.0)].copy()
    n9 = n8.sort_values('avg_age', ascending=False, kind='stable')
    n10 = n9.head(5)
    n11 = n10[['ent', 'avg_age', 'max_house_value', 'n_households']].copy()

    return n11