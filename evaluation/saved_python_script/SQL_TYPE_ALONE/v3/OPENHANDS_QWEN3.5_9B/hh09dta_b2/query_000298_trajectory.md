# query_000298

**Question:** Consider the households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes" and for which the answer to "HHM owns motor car?" is "Yes". Which 5 values of "State" occurring among these households with at least 2 of these households have the highest average "Age Interviewed" of these households? For each, also give that average, and the number of these households.

**Run:** status=finished, actions=5, prompt_tokens=82807, completion_tokens=1856, cost_usd=0.0067156215, elapsed_s=18.6

## 2. Message (user)

Answer the question below with the data in /workspace.

Data
- One Stata file per table (<table>.dta). Load each one with pd.read_stata("<table>.dta"). The code runs with pandas 2.3.3 and numpy 2.3.3.
- codebook.md describes the columns of every table (meanings and value labels). Read it.

Answer
- Save the final answer table as /workspace/result.csv (CSV with a header row). If the answer is a single value, save a one-row table.
- result.csv must hold the final answer, not an intermediate step.
- When result.csv holds the final answer, finish.

Question
Consider the households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes" and for which the answer to "HHM owns motor car?" is "Yes". Which 5 values of "State" occurring among these households with at least 2 of these households have the highest average "Age Interviewed" of these households? For each, also give that average, and the number of these households.


## 3. Action: terminal

I'll start by exploring the data structure and understanding the codebook.

```json
{
 "command": "ls -la /workspace/",
 "is_input": false,
 "timeout": null,
 "reset": false
}
```

## 4. Observation (terminal)

```
total 5120
drwxr-xr-x 7 root root     224 Dec 13 16:50 .
drwxr-xr-x 1 root root    4096 Dec 13 16:50 ..
-rw-r--r-- 1 root root   11934 Dec 13 16:50 codebook.md
-rw-r--r-- 1 root root 2433148 Nov 24 17:04 ii_ah.dta
-rw-r--r-- 1 root root  165994 Nov 24 17:04 ii_nna.dta
-rw-r--r-- 1 root root  221102 Nov 24 17:04 ii_portad.dta
-rw-r--r-- 1 root root 2396581 Nov 24 17:04 ii_se.dta
```

## 5. Action: file_editor

```json
{
 "command": "view",
 "path": "/workspace/codebook.md",
 "file_text": null,
 "old_str": null,
 "new_str": null,
 "insert_line": null,
 "view_range": null
}
```

## 6. Observation (file_editor)

```
Here's the result of running `cat -n` on /workspace/codebook.md:
     1	# Codebook of the `hh09dta_b2` tables
     2	
     3	## Table `ii_portad`
     4	
     5	Column "edad" means: Age Interviewed.
     6	
     7	Column "ent" means: State.
     8	Possible values:
     9	  - 2: Baja California
    10	  - 3: Baja California Sur
    11	  - 4: Campeche
    12	  - 5: Coahuila
    13	  - 6: Colima
    14	  - 7: Chiapas
    15	  - 9: Distrito Federal
    16	  - 10: Durango
    17	  - 11: Guanajuato
    18	  - 12: Guerrero
    19	  - 13: Hidalgo
    20	  - 14: Jalisco
    21	  - 15: Estado de México
    22	  - 16: Michoacán
    23	  - 17: Morelos
    24	  - 18: Nayarit
    25	  - 19: Nuevo León
    26	  - 20: Oaxaca
    27	  - 21: Puebla
    28	  - 22: Querétaro
    29	  - 25: Sinaloa
    30	  - 26: Sonora
    31	  - 28: Tamaulipas
    32	  - 29: Tlaxcala
    33	  - 30: Veracruz
    34	  - 31: Yucatán
    35	  - 32: Zacatecas
    36	
    37	Column "folio" means: Household ID.
    38	
    39	Column "ls" means: Individual ID.
    40	
    41	Column "rel" means: Result Interview.
    42	
    43	## Table `ii_ah`
    44	
    45	Column "folio" means: Household ID.
    46	
    47	Column "ls" means: Individual ID.
    48	
    49	Column "ah03a" means: HHM owns living house?.
    50	Possible values:
    51	  - 1: Yes
    52	  - 3: No
    53	
    54	Column "ah03b" means: HHM owns other house/building?.
    55	Possible values:
    56	  - 1: Yes
    57	  - 3: No
    58	
    59	Column "ah03c" means: HHM owns bicycles?.
    60	Possible values:
    61	  - 1: Yes
    62	  - 3: No
    63	
    64	Column "ah03d" means: HHM owns motor vehicle?.
    65	Possible values:
    66	  - 1: Yes
    67	  - 3: No
    68	
    69	Column "ah03d1" means: HHM owns motor car?.
    70	Possible values:
    71	  - 1: Yes
    72	  - 3: No
    73	
    74	Column "ah03e" means: HHM owns electronic device?.
    75	Possible values:
    76	  - 1: Yes
    77	  - 3: No
    78	
    79	Column "ah03f" means: HHM owns wash machine/stove?.
    80	Possible values:
    81	  - 1: Yes
    82	  - 3: No
    83	
    84	Column "ah03g" means: HHM owns domestic appliance?.
    85	Possible values:
    86	  - 1: Yes
    87	  - 3: No
    88	
    89	Column "ah03h" means: HHM owns financial assets/afores?.
    90	Possible values:
    91	  - 1: Yes
    92	  - 3: No
    93	
    94	Column "ah03i" means: HHM owns machinary/tractor?.
    95	Possible values:
    96	  - 1: Yes
    97	  - 3: No
    98	
    99	Column "ah03j" means: HHM owns bull/cow?.
   100	Possible values:
   101	  - 1: Yes
   102	  - 3: No
   103	
   104	Column "ah03k" means: HHM owns horses/mules?.
   105	Possible values:
   106	  - 1: Yes
   107	  - 3: No
   108	
   109	Column "ah03l" means: HHM owns pigs/goats?.
   110	Possible values:
   111	  - 1: Yes
   112	  - 3: No
   113	
   114	Column "ah03m" means: HHM owns poultry?.
   115	Possible values:
   116	  - 1: Yes
   117	  - 3: No
   118	
   119	Column "ah03n" means: HHM owns other assets?.
   120	Possible values:
   121	  - 1: Yes
   122	  - 3: No
   123	
   124	Column "ah04a_1" means: Value living house?.
   125	Possible values:
   126	  - 1: Yes
   127	  - 8: DK
   128	
   129	Column "ah04a_2" means: Value living house.
   130	
   131	Column "ah04b_1" means: Value other house?.
   132	Possible values:
   133	  - 1: Yes
   134	  - 8: DK
   135	
   136	Column "ah04b_2" means: Value other house.
   137	
   138	Column "ah04c_1" means: Value bicycles?.
   139	Possible values:
   140	  - 1: Yes
   141	  - 8: DK
   142	
   143	Column "ah04c_2" means: Value bicycles.
   144	
   145	Column "ah04d_1" means: Value motor vehicle?.
   146	Possible values:
   147	  - 1: Yes
   148	  - 8: DK
   149	
   150	Column "ah04d_2" means: Value motor vehicle.
   151	
   152	Column "ah04d1_1" means: Value motor car?.
   153	
   154	Column "ah04d1_2" means: Value motor car.
   155	
   156	Column "ah04e_1" means: Value electronic device?.
   157	Possible values:
   158	  - 1: Yes
   159	  - 8: DK
   160	
   161	Column "ah04e_2" means: Value electronic device.
   162	
   163	Column "ah04f_1" means: Value wash machine/stove?.
   164	Possible values:
   165	  - 1: Yes
   166	  - 8: DK
   167	
   168	Column "ah04f_2" means: Value wash machine/stove.
   169	
   170	Column "ah04g_1" means: Value domestic appliance?.
   171	Possible values:
   172	  - 1: Yes
   173	  - 8: DK
   174	
   175	Column "ah04g_2" means: Value domestic appliance.
   176	
   177	Column "ah04h_1" means: Value financial assets/afores?.
   178	Possible values:
   179	  - 1: Yes
   180	  - 8: DK
   181	
   182	Column "ah04h_2" means: Value financial assets/afores.
   183	
   184	Column "ah04i_1" means: Value machinary/tractor?.
   185	Possible values:
   186	  - 1: Yes
   187	  - 8: DK
   188	
   189	Column "ah04i_2" means: Value machinary/tractor.
   190	
   191	Column "ah04j_1" means: Value bull/cow?.
   192	Possible values:
   193	  - 1: Yes
   194	  - 8: DK
   195	
   196	Column "ah04j_2" means: Value bull/cow.
   197	
   198	Column "ah04k_1" means: Value horses/mules?.
   199	Possible values:
   200	  - 1: Yes
   201	  - 8: DK
   202	
   203	Column "ah04k_2" means: Value horses/mules.
   204	
   205	Column "ah04l_1" means: Value pigs/goats?.
   206	Possible values:
   207	  - 1: Yes
   208	  - 8: DK
   209	
   210	Column "ah04l_2" means: Value pigs/goats.
   211	
   212	Column "ah04m_1" means: Value poultry?.
   213	Possible values:
   214	  - 1: Yes
   215	  - 8: DK
   216	
   217	Column "ah04m_2" means: Value poultry.
   218	
   219	Column "ah04n_1" means: Value other assets?.
   220	Possible values:
   221	  - 1: Yes
   222	  - 8: DK
   223	
   224	Column "ah04n_2" means: Value other assets.
   225	
   226	## Table `ii_nna`
   227	
   228	Column "folio" means: Household ID.
   229	
   230	Column "nna01" means: HHM owns/shares non-ag business.
   231	Possible values:
   232	  - 1: Yes
   233	  - 2: No
   234	
   235	Column "nna02" means: Last 12 months number non-ag business owned/shared.
   236	
   2
```

## 7. Action: terminal

Now I understand the data structure. Let me write a Python script to answer the question:

- From `ii_se`: Filter households where "se01d" (Last 5 years HH: lost viv/neg natural disaster) = "Yes" (value 1)
- From `ii_ah`: Filter for households where "ah03d1" (HHM owns motor car?) = "Yes" (value 1)
- Join these conditions on `folio` (Household ID)
- Group by `ent` (State) from `ii_portad`
- Calculate average of "edad" (Age Interviewed) and count of households
- Keep only states with at least 2 households
- Sort by average age descending, take top 5

```json
{
 "command": "cd /workspace && python3 << 'EOF'\nimport pandas as pd\nimport numpy as np\n\n# Load all tables\nportad = pd.read_stata('/workspace/ii_portad.dta')\nah = pd.read_stata('/workspace/ii_ah.dta')\nnna = pd.read_stata('/workspace/ii_nna.dta')\nse = pd.read_stata('/workspace/ii_se.dta')\n\nprint(\"Tables loaded:\")\nprint(f\"ii_portad shape: {portad.shape}\")\nprint(f\"ii_ah shape: {ah.shape}\")\nprint(f\"ii_nna shape: {nna.shape}\")\nprint(f\"ii_se shape: {se.shape}\")\n\n# Check column names\nprint(\"\\nColumns in ii_portad:\", list(portad.columns))\nprint(\"\\nColumns in ii_ah:\", list(ah.columns))\nprint(\"\\nColumns in ii_se:\", list(se.columns))\n\n# Check value labels for relevant columns\nprint(\"\\n\\nChecking se01d values:\")\nprint(se['se01d'].value_counts())\n\nprint(\"\\n\\nChecking ah03d1 values:\")\nprint(ah['ah03d1'].value_counts())\n\nprint(\"\\n\\nChecking ent values:\")\nprint(portad['ent'].value_counts())\nEOF\n",
 "is_input": false,
 "timeout": null,
 "reset": false
}
```

## 8. Observation (terminal)

```
cd /workspace && python3 << 'EOF'
import pandas as pd
import numpy as np
# Load all tables
portad = pd.read_stata('/workspace/ii_portad.dta')
ah = pd.read_stata('/workspace/ii_ah.dta')
nna = pd.read_stata('/workspace/ii_nna.dta')
se = pd.read_stata('/workspace/ii_se.dta')
print("Tables loaded:")
print(f"ii_portad shape: {portad.shape}")
print(f"ii_ah shape: {ah.shape}")
print(f"ii_nna shape: {nna.shape}")
print(f"ii_se shape: {se.shape}")
# Check column names
print("\nColumns in ii_portad:", list(portad.columns))
print("\nColumns in ii_ah:", list(ah.columns))
print("\nColumns in ii_se:", list(se.columns))
# Check value labels for relevant columns
print("\n\nChecking se01d values:")
print(se['se01d'].value_counts())
print("\n\nChecking ah03d1 values:")
print(ah['ah03d1'].value_counts())
print("\n\nChecking ent values:")
print(portad['ent'].value_counts())
EOF
Tables loaded:
ii_portad shape: (9092, 5)
ii_ah shape: (9092, 65)
ii_nna shape: (9092, 3)
ii_se shape: (9092, 64)

Columns in ii_portad: ['edad', 'ent', 'folio', 'ls', 'rel']

Columns in ii_ah: ['ah03a', 'ah03b', 'ah03c', 'ah03d', 'ah03d1', 'ah03e', 'ah03f', 'ah03g', 'ah03h', 'ah03i', 'ah03j', 'ah03k', 'ah03l', 'ah03m', 'ah03n', 'ah04a_1', 'ah04a_2', 'ah04b_1', 'ah04b_2', 'ah04c_1', 'ah04c_2', 'ah04d1_1', 'ah04d1_2', 'ah04d_1', 'ah04d_2', 'ah04e_1', 'ah04e_2', 'ah04f_1', 'ah04f_2', 'ah04g_1', 'ah04g_2', 'ah04h_1', 'ah04h_2', 'ah04i_1', 'ah04i_2', 'ah04j_1', 'ah04j_2', 'ah04k_1', 'ah04k_2', 'ah04l_1', 'ah04l_2', 'ah04m_1', 'ah04m_2', 'ah04n_1', 'ah04n_2', 'ah05a', 'ah05b', 'ah05g', 'ah05h', 'ah05i', 'ah05n', 'ah06a_1', 'ah06a_2', 'ah06b_1', 'ah06b_2', 'ah06g_1', 'ah06g_2', 'ah06h_1', 'ah06h_2', 'ah06i_1', 'ah06i_2', 'ah06n_1', 'ah06n_2', 'folio', 'ls']

Columns in ii_se: ['folio', 'se01a', 'se01b', 'se01c', 'se01d', 'se01e', 'se01f', 'se02aa_1', 'se02aa_2', 'se02ab_1', 'se02ab_2', 'se02ac_1', 'se02ac_2', 'se02ba_1', 'se02ba_2', 'se02bb_1', 'se02bb_2', 'se02bc_1', 'se02bc_2', 'se02ca_1', 'se02ca_2', 'se02cb_1', 'se02cb_2', 'se02cc_1', 'se02cc_2', 'se02da_1', 'se02da_2', 'se02db_1', 'se02db_2', 'se02dc_1', 'se02dc_2', 'se02ea_1', 'se02ea_2', 'se02eb_1', 'se02eb_2', 'se02ec_1', 'se02ec_2', 'se02fa_1', 'se02fa_2', 'se02fb_1', 'se02fb_2', 'se02fc_1', 'se02fc_2', 'se03aa_1', 'se03ab_1', 'se03ac_1', 'se03ba_1', 'se03bb_1', 'se03bc_1', 'se03ca_1', 'se03cb_1', 'se03cc_1', 'se05_1a', 'se05_1b', 'se05_1c', 'se05_1d', 'se05_1e', 'se05_1f', 'se05_1g', 'se05_1h', 'se05_1i', 'se05_1j', 'se05_1k', 'se05_1l']


Checking se01d values:
se01d
3.0    8953
1.0      94
Name: count, dtype: int64


Checking ah03d1 values:
ah03d1
3.0    5694
1.0    3351
Name: count, dtype: int64


Checking ent values:
ent
30.0    824
19.0    792
16.0    754
25.0    701
26.0    694
15.0    686
11.0    649
10.0    620
20.0    600
14.0    491
5.0     482
21.0    440
17.0    391
3.0     374
31.0    355
9.0     201
2.0      12
28.0      9
13.0      4
22.0      3
18.0      2
7.0       2
32.0      2
12.0      1
29.0      1
6.0       1
4.0       1
Name: count, dtype: int64
```

## 9. Action: terminal

Now I can see the data. Let me write the complete analysis:

```json
{
 "command": "cd /workspace && python3 << 'EOF'\nimport pandas as pd\nimport numpy as np\n\n# Load all tables\nportad = pd.read_stata('/workspace/ii_portad.dta')\nah = pd.read_stata('/workspace/ii_ah.dta')\nse = pd.read_stata('/workspace/ii_se.dta')\n\n# Step 1: Filter households where se01d (Last 5 years HH: lost viv/neg natural disaster) = 1 (Yes)\nse_filtered = se[se['se01d'] == 1].copy()\nprint(f\"Households with natural disaster loss: {len(se_filtered)}\")\n\n# Step 2: Filter for households where ah03d1 (HHM owns motor car?) = 1 (Yes)\nah_filtered = ah[ah['ah03d1'] == 1].copy()\nprint(f\"Households owning motor car: {len(ah_filtered)}\")\n\n# Step 3: Merge on folio (Household ID) to get intersection\nmerged = pd.merge(se_filtered, ah_filtered, on='folio', how='inner')\nprint(f\"Intersection (disaster loss AND motor car): {len(merged)}\")\n\n# Step 4: Merge with portad to get State (ent) and Age Interviewed (edad)\nfinal_data = pd.merge(merged, portad[['folio', 'ent', 'edad']], on='folio', how='left')\nprint(f\"After merge with portad: {len(final_data)}\")\n\n# Check if there are any missing values\nprint(f\"\\nMissing ent values: {final_data['ent'].isna().sum()}\")\nprint(f\"Missing edad values: {final_data['edad'].isna().sum()}\")\n\n# Step 5: Group by State (ent), calculate average age and count\ngrouped = final_data.groupby('ent').agg(\n    avg_age=('edad', 'mean'),\n    count_households=('folio', 'count')\n).reset_index()\n\n# Rename ent to state for clarity\ngrouped.columns = ['state_code', 'avg_age', 'count_households']\n\n# Step 6: Filter states with at least 2 households\nfiltered_states = grouped[grouped['count_households'] >= 2]\nprint(f\"\\nStates with at least 2 households: {len(filtered_states)}\")\n\n# Sort by average age descending and take top 5\ntop5 = filtered_states.sort_values('avg_age', ascending=False).head(5)\n\n# Add state names based on codebook\nstate_names = {\n    2: 'Baja California',\n    3: 'Baja California Sur',\n    4: 'Campeche',\n    5: 'Coahuila',\n    6: 'Colima',\n    7: 'Chiapas',\n    9: 'Distrito Federal',\n    10: 'Durango',\n    11: 'Guanajuato',\n    12: 'Guerrero',\n    13: 'Hidalgo',\n    14: 'Jalisco',\n    15: 'Estado de México',\n    16: 'Michoacán',\n    17: 'Morelos',\n    18: 'Nayarit',\n    19: 'Nuevo León',\n    20: 'Oaxaca',\n    21: 'Puebla',\n    22: 'Querétaro',\n    25: 'Sinaloa',\n    26: 'Sonora',\n    28: 'Tamaulipas',\n    29: 'Tlaxcala',\n    30: 'Veracruz',\n    31: 'Yucatán',\n    32: 'Zacatecas'\n}\n\ntop5['state_name'] = top5['state_code'].map(state_names)\n\nprint(\"\\nTop 5 states by average Age Interviewed:\")\nprint(top5.to_string(index=False))\n\n# Save result\nresult = top5[['state_name', 'avg_age', 'count_households']]\nresult.to_csv('/workspace/result.csv', index=False)\nprint(\"\\nSaved to /workspace/result.csv\")\nprint(result.to_string(index=False))\nEOF\n",
 "is_input": false,
 "timeout": null,
 "reset": false
}
```

## 10. Observation (terminal)

```
cd /workspace && python3 << 'EOF'
import pandas as pd
import numpy as np
# Load all tables
portad = pd.read_stata('/workspace/ii_portad.dta')
ah = pd.read_stata('/workspace/ii_ah.dta')
se = pd.read_stata('/workspace/ii_se.dta')
# Step 1: Filter households where se01d (Last 5 years HH: lost viv/neg natural disaster) = 1 (Yes)
se_filtered = se[se['se01d'] == 1].copy()
print(f"Households with natural disaster loss: {len(se_filtered)}")
# Step 2: Filter for households where ah03d1 (HHM owns motor car?) = 1 (Yes)
ah_filtered = ah[ah['ah03d1'] == 1].copy()
print(f"Households owning motor car: {len(ah_filtered)}")
# Step 3: Merge on folio (Household ID) to get intersection
merged = pd.merge(se_filtered, ah_filtered, on='folio', how='inner')
print(f"Intersection (disaster loss AND motor car): {len(merged)}")
# Step 4: Merge with portad to get State (ent) and Age Interviewed (edad)
final_data = pd.merge(merged, portad[['folio', 'ent', 'edad']], on='folio', how='left')
print(f"After merge with portad: {len(final_data)}")
# Check if there are any missing values
print(f"\nMissing ent values: {final_data['ent'].isna().sum()}")
print(f"Missing edad values: {final_data['edad'].isna().sum()}")
# Step 5: Group by State (ent), calculate average age and count
grouped = final_data.groupby('ent').agg(
    avg_age=('edad', 'mean'),
    count_households=('folio', 'count')
).reset_index()
# Rename ent to state for clarity
grouped.columns = ['state_code', 'avg_age', 'count_households']
# Step 6: Filter states with at least 2 households
filtered_states = grouped[grouped['count_households'] >= 2]
print(f"\nStates with at least 2 households: {len(filtered_states)}")
# Sort by average age descending and take top 5
top5 = filtered_states.sort_values('avg_age', ascending=False).head(5)
# Add state names based on codebook
state_names = {
    2: 'Baja California',
    3: 'Baja California Sur',
    4: 'Campeche',
    5: 'Coahuila',
    6: 'Colima',
    7: 'Chiapas',
    9: 'Distrito Federal',
    10: 'Durango',
    11: 'Guanajuato',
    12: 'Guerrero',
    13: 'Hidalgo',
    14: 'Jalisco',
    15: 'Estado de México',
    16: 'Michoacán',
    17: 'Morelos',
    18: 'Nayarit',
    19: 'Nuevo León',
    20: 'Oaxaca',
    21: 'Puebla',
    22: 'Querétaro',
    25: 'Sinaloa',
    26: 'Sonora',
    28: 'Tamaulipas',
    29: 'Tlaxcala',
    30: 'Veracruz',
    31: 'Yucatán',
    32: 'Zacatecas'
}
top5['state_name'] = top5['state_code'].map(state_names)
print("\nTop 5 states by average Age Interviewed:")
print(top5.to_string(index=False))
# Save result
result = top5[['state_name', 'avg_age', 'count_households']]
result.to_csv('/workspace/result.csv', index=False)
print("\nSaved to /workspace/result.csv")
print(result.to_string(index=False))
EOF
Households with natural disaster loss: 94
Households owning motor car: 3351
Intersection (disaster loss AND motor car): 43
After merge with portad: 43

Missing ent values: 0
Missing edad values: 0

States with at least 2 households: 6

Top 5 states by average Age Interviewed:
 state_code   avg_age  count_households          state_name
       19.0 53.500000                 2          Nuevo León
       10.0 53.250000                 4             Durango
       30.0 50.000000                 2            Veracruz
        3.0 44.666668                24 Baja California Sur
       25.0 41.000000                 2             Sinaloa

Saved to /workspace/result.csv
         state_name   avg_age  count_households
         Nuevo León 53.500000                 2
            Durango 53.250000                 4
           Veracruz 50.000000                 2
Baja California Sur 44.666668                24
            Sinaloa 41.000000                 2
```

## 11. Action: terminal

Let me verify the result file was saved correctly:

```json
{
 "command": "cat /workspace/result.csv",
 "is_input": false,
 "timeout": null,
 "reset": false
}
```

## 12. Observation (terminal)

```
state_name,avg_age,count_households
Nuevo León,53.5,2
Durango,53.25,4
Veracruz,50.0,2
Baja California Sur,44.666668,24
Sinaloa,41.0,2
```

## 13. Message (assistant)

The task is complete. I've analyzed the data and saved the results to `/workspace/result.csv`.

**Summary:**
- Filtered households where "Last 5 years HH: lost viv/neg natural disaster" = Yes (94 households)
- Further filtered for those who also have "HHM owns motor car?" = Yes (3,351 households total, 43 in intersection)
- Found 6 states with at least 2 of these households
- Identified the top 5 states by highest average "Age Interviewed":

| State | Average Age Interviewed | Number of Households |
|-------|------------------------|---------------------|
| Nuevo León | 53.5 | 2 |
| Durango | 53.25 | 4 |
| Veracruz | 50.0 | 2 |
| Baja California Sur | 44.67 | 24 |
| Sinaloa | 41.0 | 2 |
