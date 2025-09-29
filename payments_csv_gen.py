import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Define date range (52 weeks, from ~1 year ago to today)
start_date = datetime(2024, 9, 29)
end_date = datetime(2025, 9, 28)
date_range = pd.date_range(start=start_date, end=end_date, freq='min')

# Texas A&M home football game dates for 2024 and 2025
home_games = [
    # 2024
    datetime(2024, 10, 5),   # vs Missouri
    datetime(2024, 10, 26),  # vs LSU
    datetime(2024, 11, 16),  # vs New Mexico State
    datetime(2024, 11, 30),  # vs Texas
    # 2025
    datetime(2025, 8, 30),   # vs UTSA
    datetime(2025, 9, 6),    # vs Utah State
    datetime(2025, 9, 27),   # vs Auburn
    datetime(2025, 10, 4),   # vs Mississippi State
    datetime(2025, 10, 11),  # vs Florida
    datetime(2025, 11, 1),   # vs South Carolina
    datetime(2025, 11, 15)   # vs New Mexico
]

# Semester start peaks (first days of Spring 2025 and Fall 2025 semesters)
semester_peaks = [datetime(2025, 1, 13), datetime(2025, 8, 25)]

# Summer dip period (reduced activity during summer vacation)
summer_dip_start = datetime(2025, 5, 10)
summer_dip_end = datetime(2025, 8, 24)

# Parameters
np.random.seed(42)
target_sales = np.random.uniform(1_000_000, 1_200_000)  # Random total between 1M and 1.2M
avg_transaction = 12.50   # Average transaction amount
methods = ['credit_card', 'debit_card', 'cash', 'mobile']
method_weights = [0.6, 0.15, 0.15, 0.1]  # Probabilities for payment methods

# Estimate number of transactions
n_transactions = int(target_sales / avg_transaction)  # ~80,000 to ~96,000 transactions

# Generate transaction timestamps with varying density
base_rate = n_transactions / len(date_range)  # Baseline transactions per minute
timestamps = []
for dt in date_range:
    rate = base_rate
    if summer_dip_start <= dt <= summer_dip_end:
        rate *= 0.2  # 5x lower during summer dip
    if dt.date() in [d.date() for d in semester_peaks]:
        rate *= 50  # 50x for semester start peaks
    elif dt.date() in [d.date() for d in home_games]:
        rate *= 5   # 5x for home game days
    if np.random.random() < rate:
        timestamps.append(dt)

# Adjust to match target transaction count
if len(timestamps) > n_transactions:
    timestamps = np.random.choice(timestamps, n_transactions, replace=False).tolist()
elif len(timestamps) < n_transactions:
    extra_timestamps = np.random.choice(date_range, n_transactions - len(timestamps), replace=True).tolist()
    extra_timestamps = [pd.Timestamp(t) for t in extra_timestamps]
    timestamps.extend(extra_timestamps)

# Sort timestamps
timestamps = sorted(timestamps, key=lambda x: x)

# Generate payment data
payment_ids = list(range(1, n_transactions + 1))
order_ids = list(range(10001, 10001 + n_transactions))
methods_list = np.random.choice(methods, n_transactions, p=method_weights)
auth_ref_list = [np.random.choice([None, ''.join(np.random.choice(list('0123456789ABCDEF'), 10))], p=[0.3, 0.7]) for _ in range(n_transactions)]
amounts = []
details = []

main_types = ['Bowl', 'Plate', 'Bigger Plate']
main_base_prices = {'Bowl': 8.50, 'Plate': 10.10, 'Bigger Plate': 11.70}
main_drink_prices = {'Bowl + Drink': 10.70, 'Plate + Drink': 12.30, 'Bigger Plate + Drink': 13.90}
drink_sizes = ['Small Fountain Drink', 'Medium Fountain Drink', 'Large Fountain Drink']
drink_prices = {'Small Fountain Drink': 2.20, 'Medium Fountain Drink': 2.40, 'Large Fountain Drink': 2.60}
app_types = ['Egg Roll', 'Spring Roll', 'Crab Rangoon']

for i in range(n_transactions):
    order_items = []  # list of (item_name, price)
    
    # Decide if order has a main item
    has_main = np.random.choice([True, False], p=[0.8, 0.2])
    with_drink = False
    if has_main:
        main = np.random.choice(main_types, p=[0.4, 0.4, 0.2])
        with_drink = np.random.random() < 0.5
        if with_drink:
            main_name = main + ' + Drink'
            main_price = main_drink_prices[main_name]
        else:
            main_name = main
            main_price = main_base_prices[main]
        order_items.append((main_name, main_price))
    
    # Add small a-la-carte normal (lower frequency)
    if np.random.random() < 0.15:
        order_items.append(('Small A-La-Carte Normal', 5.40))
    
    # Add small a-la-carte premium (half frequency of normal)
    if np.random.random() < 0.075:
        order_items.append(('Small A-La-Carte Premium', 6.90))
    
    # Add large a-la-carte normal (lower frequency)
    if np.random.random() < 0.1:
        order_items.append(('Large A-La-Carte Normal', 11.40))
    
    # Add large a-la-carte premium (half frequency of normal)
    if np.random.random() < 0.05:
        order_items.append(('Large A-La-Carte Premium', 15.90))
    
    # Add medium side (half frequency of premium a-la-carte)
    if np.random.random() < 0.025:
        order_items.append(('Medium Side', 4.60))
    
    # Add large side (half frequency of premium a-la-carte)
    if np.random.random() < 0.025:
        order_items.append(('Large Side', 5.60))
    
    # Add appetizer (same frequency as sides)
    if np.random.random() < 0.025:
        app = np.random.choice(app_types)
        order_items.append((app, 2.10))
    
    # Add separate drink only if no bundled drink, with higher frequency if no main
    if not with_drink:
        p_drink = 0.8 if not has_main else 0.3
        if np.random.random() < p_drink:
            drink_size = np.random.choice(drink_sizes, p=[0.3, 0.5, 0.2])
            drink_price = drink_prices[drink_size]
            order_items.append((drink_size, drink_price))
    
    # If no items, add a default drink to avoid zero amount
    if not order_items:
        drink_size = np.random.choice(drink_sizes, p=[0.3, 0.5, 0.2])
        drink_price = drink_prices[drink_size]
        order_items.append((drink_size, drink_price))
    
    # Calculate original amount
    amount = sum(price for _, price in order_items)
    amounts.append(amount)
    
    # Add to details
    for name, price in order_items:
        details.append({'order_id': order_ids[i], 'item': name, 'price': price})

# Adjust amounts and details to hit target sales
current_total = sum(amounts)
adjustment_factor = target_sales / current_total if current_total > 0 else 1.0
amounts = [round(a * adjustment_factor, 2) for a in amounts]

# Adjust prices in details
for d in details:
    d['price'] = round(d['price'] * adjustment_factor, 2)

# Create payments DataFrame
data = {
    'payment_id': payment_ids,
    'order_id': order_ids,
    'method': methods_list,
    'amount': amounts,
    'paid_at': timestamps,
    'auth_ref': auth_ref_list
}
df = pd.DataFrame(data)

# Save payments CSV
df.to_csv('panda_express_payments.csv', index=False)

# Create and save order details CSV
df_details = pd.DataFrame(details)
df_details.to_csv('panda_express_order_details.csv', index=False)

# Verify totals
print(f"Total sales: ${df['amount'].sum():,.2f}")
print(f"Number of transactions: {len(df):,}")
print(f"Date range: {df['paid_at'].min()} to {df['paid_at'].max()}")
for peak in semester_peaks:
    peak_total = df[df['paid_at'].dt.date == peak.date()]['amount'].sum()
    print(f"Semester peak {peak.date()}: ${peak_total:,.2f}")
for game in home_games:
    game_total = df[df['paid_at'].dt.date == game.date()]['amount'].sum()
    print(f"Home game {game.date()}: ${game_total:,.2f}")
print(f"Summer dip period: {summer_dip_start.date()} to {summer_dip_end.date()}")