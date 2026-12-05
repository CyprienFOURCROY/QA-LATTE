import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = tables['ii_crh'].copy()
    n3 = n2[(n2['crh04_1'] == 1)].copy()
    n4 = tables['ii_vlh'].copy()
    n5 = n4[(n4['vlh01p'].isin([1, 2]))].copy()
    n6 = tables['ii_inr'].copy()
    n7 = n6[(n6['inr02d'] == 1)].copy()
    n8 = n1.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.merge(n5, left_on='folio', right_on='folio', how='inner', sort=False)
    n10 = n9.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n11 = n10.groupby(['ent'], as_index=False, dropna=True, sort=True).agg(total_households=('folio', 'count'), households_with_year_lived=('vlh02_2', 'count'), avg_debt_value=('crh04_2', 'mean'))
    n12 = n11.sort_values('total_households', ascending=False, kind='stable')
    n13 = n12.head(10)

    return n13