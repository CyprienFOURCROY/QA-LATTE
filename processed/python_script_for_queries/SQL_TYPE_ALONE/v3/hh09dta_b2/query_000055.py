import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_household_age=('edad', 'mean'))
    n3 = tables['ii_ah'].copy()
    n4 = n3.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(total_electronic_value=('ah04e_2', 'sum'))
    n5 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n6 = tables['ii_in'].copy()
    n7 = n6[(n6['in03a'] == 1.0)].copy()
    n8 = n7[['folio']].copy()
    n9 = n5.merge(n8, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.sort_values('total_electronic_value', ascending=False, kind='stable')
    n11 = n10.head(10)

    return n11