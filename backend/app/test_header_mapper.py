
import pandas as pd

from app.services.header_mapper import standardize_account_headers


data = {
    "Acct No": ["1234567890", "9876543210"],
    "Customer Name": ["Rahul", "Amit"],
    "Acct Type": ["Savings", "Current"],
    "Available Balance": [5000, 10000],
    "Currency": ["INR", "INR"],
    "IFSC": ["ABCD0123456", "EFGH0123456"]
}

df = pd.DataFrame(data)

print("Before mapping:")
print(df.columns.tolist())

df = standardize_account_headers(df)

print("\nAfter mapping:")
print(df.columns.tolist())

print("\nData:")
print(df)
