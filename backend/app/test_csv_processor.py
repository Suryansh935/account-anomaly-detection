from app.services.csv_processor import validate_account_row

account = {
    "account_number": "1234567890",
    "account_holder": "Rahul Sharma",
    "account_type": "savings",
    "balance": -5000.00,
    "currency": "kINR",
    "account_status": "lctive",
    "ifsc_code": "ABCD0123456"
}

anomalies = validate_account_row(account)

print("Detected anomalies:")

for anomaly in anomalies:
    print(anomaly)

print("Total anomalies:", len(anomalies))