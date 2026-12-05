import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1[(n1['ent'] == 20.0)].copy()
    n3 = n2.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(mean_household_age=('edad', 'mean'))
    n4 = tables['ii_se'].copy()
    n5 = n4[(n4['se01d'] == 1.0)].copy()
    n6 = tables['ii_vlh'].copy()
    n7 = n6[(n6['vlh04'] == 4.0)].copy()
    n8 = n5.merge(n7, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n3[n3['folio'].isin(n8['folio'])].copy()
    n10 = pd.DataFrame({'overall_avg_age': [n9['mean_household_age'].mean()], 'matching_households_count': [n9['folio'].count()]})

    return n10