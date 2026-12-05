import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(min_edad=('edad', 'min'))
    n3 = tables['ii_crh'].copy()
    n4 = n2.merge(n3, left_on='folio', right_on='folio', how='inner', sort=False)
    n5 = n4[(n4['crh02_1'] == 1)].copy()
    n6 = pd.DataFrame({'total_debt_value': [n5['crh02_2'].sum()], 'n_indebted_households': [n5['folio'].count()]})
    n7 = n6[(n6['n_indebted_households'] >= 50) & (n6['total_debt_value'] > 100000)].copy()
    n8 = n7[['total_debt_value', 'n_indebted_households']].copy()
    n9 = n8.sort_values('total_debt_value', ascending=False, kind='stable')
    n10 = n9.head(10)

    return n10