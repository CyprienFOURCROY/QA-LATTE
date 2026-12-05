import pandas as pd

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    n1 = tables['ii_portad'].copy()
    n2 = n1.groupby(['folio'], as_index=False, dropna=True, sort=True).agg(avg_member_age=('edad', 'mean'), household_size=('folio', 'count'))
    n3 = tables['ii_se'].copy()
    n4 = n3[['folio', 'se01d']].copy()
    n5 = tables['ii_crh'].copy()
    n6 = n5[['folio', 'crh02_1']].copy()
    n7 = n2.merge(n4, left_on='folio', right_on='folio', how='inner', sort=False)
    n8 = n7.merge(n6, left_on='folio', right_on='folio', how='inner', sort=False)
    n9 = n8.groupby(['se01d', 'crh02_1'], as_index=False, dropna=True, sort=True).agg(mean_household_age=('avg_member_age', 'mean'), household_count=('folio', 'count'))
    n10 = n9[(n9['se01d'] == 1.0) & (n9['crh02_1'] == 1.0)].copy()
    n11 = n10[['se01d', 'crh02_1', 'mean_household_age', 'household_count']].copy()

    return n11