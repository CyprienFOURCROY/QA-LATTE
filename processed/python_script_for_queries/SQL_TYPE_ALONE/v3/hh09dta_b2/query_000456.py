import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[['folio', 'ent']].copy()
    n3 = tables['ii_su'].copy()
    n4 = n3[(n3['su01'] == 1.0)].copy()
    n5 = tables['ii_in'].copy()
    n6 = n4.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n7 = n6.merge(n2, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(avg_gov_prog_income=('in02a10', 'mean'))
    n9 = n8[(n8['avg_gov_prog_income'] > 0.0)].copy()
    n10 = n9.sort_values('avg_gov_prog_income', ascending=False, kind='stable')
    n11 = n10.head(5)

    return n11