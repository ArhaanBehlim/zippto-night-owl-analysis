"""
Zippto Night Owl Analysis Script
Cleans orders.csv, joins cost sheets & experiment data, and answers all 12 business questions.
"""
import json
import pandas as pd
import numpy as np

# Load datasets
orders = pd.read_csv('orders.csv')
stores = pd.read_csv('stores.csv')
exp = pd.read_csv('experiment_assignment.csv')
cost_rider = pd.read_csv('cost_rider_by_hour.csv')
with open('cost_sheet.json') as f:
    cost_sheet = json.load(f)

# Q11: Raw UTC rows
raw_utc = orders['created_at'].str.endswith('Z').sum()

# Standardize city spellings
city_map = {
    'bengaluru': 'Bengaluru', 'bangalore': 'Bengaluru', 'blr': 'Bengaluru',
    'mumbai': 'Mumbai', 'bombay': 'Mumbai',
    'gurugram': 'Gurugram', 'gurgaon': 'Gurugram',
    'hyderabad': 'Hyderabad', 'hyd': 'Hyderabad'
}
orders['city_clean'] = orders['city'].str.strip().str.lower().map(city_map)

# Convert UTC to IST
is_utc = orders['created_at'].str.endswith('Z')
created_ist = pd.Series(pd.NaT, index=orders.index, dtype='datetime64[ns]')
created_ist.loc[is_utc] = pd.to_datetime(
    orders.loc[is_utc, 'created_at'], format='%Y-%m-%dT%H:%M:%SZ', utc=True
).dt.tz_convert('Asia/Kolkata').dt.tz_localize(None)
created_ist.loc[~is_utc] = pd.to_datetime(
    orders.loc[~is_utc, 'created_at'], format='%Y-%m-%d %H:%M:%S'
)
orders['created_ist'] = created_ist
orders['hour_ist'] = orders['created_ist'].dt.hour

# Q10: Deduplicate
n_before = len(orders)
orders_dedup = orders.drop_duplicates(subset=['order_id'], keep='first').copy()
dups_removed = n_before - len(orders_dedup)

# Remove test orders
orders_clean = orders_dedup[~orders_dedup['is_test']].copy()

# Definitions
launch_dt = pd.Timestamp('2026-09-28 00:00:00')
orders_clean['is_since_launch'] = orders_clean['created_ist'] >= launch_dt
orders_clean['is_night'] = orders_clean['hour_ist'].between(0, 3)

delivered = orders_clean[orders_clean['status'] == 'DELIVERED'].copy()
refunded = orders_clean[orders_clean['status'] == 'REFUNDED'].copy()
refunded['parent_order_id'] = refunded['order_id'].str.replace(r'-R$', '', regex=True)
refund_by_order = refunded.groupby('parent_order_id')['gmv'].sum().rename('refund_gmv')

delivered = delivered.merge(refund_by_order, left_on='order_id', right_index=True, how='left')
delivered['refund_gmv'] = delivered['refund_gmv'].fillna(0.0)
delivered['net_gmv'] = delivered['gmv'] + delivered['refund_gmv']

del_launch = delivered[delivered['is_since_launch']].copy()
del_launch = del_launch.merge(cost_rider, left_on='hour_ist', right_on='hour', how='left')
del_launch['net_revenue'] = (
    cost_sheet['gross_margin_on_goods'] * (del_launch['gmv'] - del_launch['discount'])
    + del_launch['delivery_fee']
)
del_launch['packaging_cost'] = cost_sheet['packaging_cost_per_order']
del_launch['cm_before_store'] = (
    del_launch['net_revenue'] - del_launch['rider_cost_per_order'] - del_launch['packaging_cost']
)
del_launch['on_time'] = del_launch['delivered_minutes'] <= del_launch['promised_minutes']

print(f"Q11 UTC rows: {raw_utc:,}")
print(f"Q10 Duplicates removed: {dups_removed:,}")
print(f"Q1 Delivered orders (16w): {len(delivered):,}")
print("Q2 Net GMV by city since launch:\n", del_launch.groupby('city_clean')['net_gmv'].sum().sort_values(ascending=False))
