import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import hashlib
import string
from enum import Enum

# Define Role Enum
class Role(Enum):
    OWNER = "owner"
    MANAGER = "manager"
    CASHIER = "cashier"
    COOK = "cook"
    ANYPOSITION = "anyposition"

# Function to generate random string for password hash
def generate_password_hash():
    return hashlib.sha256(''.join(random.choices(string.ascii_letters + string.digits, k=10)).encode()).hexdigest()

# Function to generate random name
def generate_random_name():
    first_names = ["John", "Jane", "Alex", "Emily", "Michael", "Sarah", "David", "Lisa", "Chris", "Emma"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis"]
    return f"{random.choice(first_names)} {random.choice(last_names)}"

# Calculate number of employees needed for active workforce
# Assumptions: 
# - Panda Express open 18 hours/day, 6 days/week
# - Average shift: 8 hours
# - Need 5 employees per shift to cover roles
# - Account for days off, vacations, etc. (1.5x multiplier)
hours_per_week = 18 * 6  # 108 hours
shifts_per_week = hours_per_week / 8  # 13.5 shifts
employees_needed = int(shifts_per_week * 5 * 1.5)  # ~101 employees for active workforce

# Role distribution: 2:3:5 ratio for Cashier:Cook:AnyPosition, 1 Owner, up to 3 Managers
total_ratio_parts = 2 + 3 + 5  # 10 parts for Cashier, Cook, AnyPosition
num_cashiers = int(employees_needed * 0.9 * (2 / total_ratio_parts))  # 90% of employees for ratio roles
num_cooks = int(employees_needed * 0.9 * (3 / total_ratio_parts))
num_anyposition = int(employees_needed * 0.9 * (5 / total_ratio_parts))
num_managers = min(3, int(employees_needed * 0.09))  # Up to 3 managers
num_owner = 1  # Exactly 1 owner
total_active_employees = num_owner + num_managers + num_cashiers + num_cooks + num_anyposition

# Adjust total_active_employees to match employees_needed
while total_active_employees < employees_needed:
    num_anyposition += 1
    total_active_employees = num_owner + num_managers + num_cashiers + num_cooks + num_anyposition

# Add 200–300 inactive employees
num_inactive_employees = random.randint(200, 300)
inactive_cashiers = int(num_inactive_employees * (2 / total_ratio_parts))
inactive_cooks = int(num_inactive_employees * (3 / total_ratio_parts))
inactive_anyposition = int(num_inactive_employees * (5 / total_ratio_parts))
num_inactive_managers = random.randint(3, 6)  # A few inactive managers
total_employees = total_active_employees + num_inactive_employees + num_inactive_managers

# Generate employee data
np.random.seed(42)  # For reproducibility
current_date = datetime(2025, 9, 28)
data = {
    "name": [],
    "role": [],
    "password_hash": [],
    "is_active": [],
    "created_at": []
}

# Add Owner (never replaced)
data["name"].append(generate_random_name())
data["role"].append(Role.OWNER.value)
data["password_hash"].append(generate_password_hash())
data["is_active"].append(True)
data["created_at"].append(current_date - timedelta(days=1825))  # Owner created 5 years ago

# Add Managers (up to 3 active, plus inactive from 3–5 years ago)
inactive_manager_ids = []
for i in range(num_managers):
    data["name"].append(generate_random_name())
    data["role"].append(Role.MANAGER.value)
    data["password_hash"].append(generate_password_hash())
    created_at = current_date - timedelta(days=random.randint(0, 1095))  # 0 to 3 years
    data["created_at"].append(created_at)
    days_employed = (current_date - created_at).days
    data["is_active"].append(days_employed <= 1095)  # Active if within 3 years

# Add inactive Managers from 3–5 years ago
for i in range(num_inactive_managers):
    data["name"].append(generate_random_name())
    data["role"].append(Role.MANAGER.value)
    data["password_hash"].append(generate_password_hash())
    created_at = current_date - timedelta(days=random.randint(1095, 1825))  # 3–5 years ago
    data["created_at"].append(created_at)
    data["is_active"].append(False)  # Inactive

# Add active Cashiers, Cooks, and AnyPosition
for role, count in [(Role.CASHIER, num_cashiers), (Role.COOK, num_cooks), (Role.ANYPOSITION, num_anyposition)]:
    for _ in range(count):
        data["name"].append(generate_random_name())
        data["role"].append(role.value)
        data["password_hash"].append(generate_password_hash())
        created_at = current_date - timedelta(days=random.randint(0, 1825))  # Up to 5 years
        data["created_at"].append(created_at)
        days_employed = (current_date - created_at).days
        inactive_prob = min(0.8, days_employed / 1825 * 0.5)  # Max 80% for oldest
        data["is_active"].append(np.random.random() > inactive_prob)

# Add inactive Cashiers, Cooks, and AnyPosition
for role, count in [(Role.CASHIER, inactive_cashiers), (Role.COOK, inactive_cooks), (Role.ANYPOSITION, inactive_anyposition)]:
    for _ in range(count):
        data["name"].append(generate_random_name())
        data["role"].append(role.value)
        data["password_hash"].append(generate_password_hash())
        created_at = current_date - timedelta(days=random.randint(0, 1825))  # Up to 5 years
        data["created_at"].append(created_at)
        data["is_active"].append(False)  # Inactive

# Create DataFrame
df = pd.DataFrame(data)

# Sort by created_at (ascending, oldest first)
df = df.sort_values(by="created_at", ascending=True)

# Assign employee_id based on sorted created_at order
df["employee_id"] = range(1, len(df) + 1)

# Identify inactive Manager IDs from 3–5 years ago
inactive_manager_ids = df[
    (df["role"] == Role.MANAGER.value) &
    (~df["is_active"]) &
    ((current_date - df["created_at"]).dt.days >= 1095) &
    ((current_date - df["created_at"]).dt.days <= 1825)
]["employee_id"].tolist()

# Save to CSV, maintaining created_at sort order
df.to_csv("panda_express_employees.csv", index=False)

# Display results
print(df.head())
print(f"\nTotal employees: {len(df)}")
print(f"Active employees: {df['is_active'].sum()}")
print(f"Inactive employees: {len(df) - df['is_active'].sum()}")
print(f"\nRole distribution:")
print(df['role'].value_counts())
print(f"\nInactive Manager IDs (from 3–5 years ago): {inactive_manager_ids if inactive_manager_ids else 'None'}")