import pandas as pd
from datetime import datetime, timedelta
import random
import numpy as np

# Load the payments CSV
df = pd.read_csv('panda_express_payments.csv')

# Ensure order_id is unique; if not, group and take the first paid_at
orders_df = df.drop_duplicates(subset='order_id', keep='first')

# Load the employees CSV
employees_df = pd.read_csv('panda_express_employees.csv')

# Convert dates
employees_df['created_at'] = pd.to_datetime(employees_df['created_at'])

# Eligible roles
eligible_roles = ['cashier', 'anyposition', 'manager', 'owner']

# Filter active employees with eligible roles
active_employees = employees_df[employees_df['is_active'] & employees_df['role'].isin(eligible_roles)]

# Convert paid_at to datetime
orders_df['paid_at'] = pd.to_datetime(orders_df['paid_at'])

# Define the recent week (from 2025-09-21 to 2025-09-27)
recent_week_start = pd.to_datetime('2025-09-21 00:00:00')
recent_week_end = pd.to_datetime('2025-09-27 23:59:59')

# Determine status and closed_at
def get_status(row):
 # For orders in the recent week, 10% chance of pending
    if recent_week_start <= row['paid_at'] <= recent_week_end:
        if random.random() < 0.10 and row['method'] != 'cash':
            return 'pending'
    
    # Otherwise, completed if cash or has auth_ref, else pending
    if row['method'] == 'cash' or (pd.notnull(row['auth_ref']) and row['auth_ref'] != ''):
        return 'completed'
    else:
        return random.choices(['cancelled', 'completed'], weights=[10, 90], k=1)[0]

# Set random seed for reproducibility
random.seed(42)

# Convert paid_at to datetime
orders_df['paid_at'] = pd.to_datetime(orders_df['paid_at'], errors='coerce')

# Apply status logic
orders_df['status'] = orders_df.apply(get_status, axis=1)
orders_df['closed_at'] = np.where(orders_df['status'] == 'completed', orders_df['paid_at'], pd.NaT)
orders_df['closed_at'] = pd.to_datetime(orders_df['closed_at'], errors='coerce')  # Ensure datetime type

# Set opened_at to paid_at minus random 5-30 minutes
deltas = [timedelta(minutes=random.randint(5, 30)) for _ in range(len(orders_df))]
orders_df['opened_at'] = orders_df['paid_at'] - pd.Series(deltas)

# Set dine_option randomly
dine_options = ['dine_in', 'takeout', 'delivery']
orders_df['dine_option'] = [random.choice(dine_options) for _ in range(len(orders_df))]

# Function to get random eligible employee_id for a given date
def get_random_employee(date):
    avail = active_employees[active_employees['created_at'] < date]
    if avail.empty:
        return 1  # Default to first employee if none available (e.g., early dates)
    return random.choice(avail['employee_id'].values)

# Assign employee_id
orders_df['employee_id'] = orders_df['paid_at'].apply(get_random_employee)

# Prepare the DataFrame with required columns
orders_df = orders_df[['order_id', 'opened_at', 'closed_at', 'status', 'dine_option', 'employee_id']]

# Save to CSV
orders_df.to_csv('orders.csv', index=False)