import pandas as pd
import re
from app.services.header_mapper import standardize_account_headers
from decimal import Decimal, InvalidOperation

def load_and_standardize_csv(file_path):

    df = pd.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False
    )

    df = standardize_account_headers(df)

    return df


def normalize_account_row(row):

    row["account_number"] = str(row["account_number"]).strip().upper()

    row["account_holder"] = str(row["account_holder"]).strip()

    row["account_type"] = str(row.get("account_type", "")).strip().lower()

    row["balance"] = str(row["balance"]).strip()

    row["currency"] = str(row["currency"]).strip().upper()

    row["account_status"] = str(row.get("account_status", "")).strip().lower()

    row["ifsc_code"] = str(row.get("ifsc_code", "")).strip().upper()

    return row


def validate_ifsc(ifsc_code):

    anomalies = []

    pattern = r"^[A-Z]{4}0[A-Z0-9]{6}$"

    if not ifsc_code:
        anomalies.append({
            "code": "INVALID_IFSC",
            "description": "IFSC code cannot be empty"
        })

    elif not re.fullmatch(pattern, ifsc_code):
        anomalies.append({
            "code": "INVALID_IFSC",
            "description": f"Malformed IFSC code: {ifsc_code}"
        })

    return anomalies


def validate_account_number(account_number):

    anomalies = []

    if not account_number:
        anomalies.append({
            "code": "INVALID_ACCOUNT_NUMBER",
            "description": "Account number is empty"
        })

    elif len(account_number) < 10 or len(account_number) > 20:
        anomalies.append({
            "code": "INVALID_ACCOUNT_NUMBER_LENGTH",
            "description": "Account number must be between 10 and 20 characters"
        })

    elif not account_number.isalnum():
        anomalies.append({
            "code": "INVALID_ACCOUNT_NUMBER_FORMAT",
            "description": "Account number must contain only letters and digits"
        })
    elif account_number.startswith("0"):
        anomalies.append({
            "code": "LEADING_ZERO_ACCOUNT_NUMBER",
            "description": "Account number should not start with zero"
        })
    return anomalies



def validate_account_holder(account_holder):

    anomalies = []

    if not account_holder or not account_holder.strip():
        anomalies.append({
            "code": "EMPTY_ACCOUNT_HOLDER",
            "description": "Account holder name cannot be empty"
        })

    elif len(account_holder) > 100:
        anomalies.append({
            "code": "ACCOUNT_HOLDER_TOO_LONG",
            "description": "Account holder name cannot exceed 100 characters"
        })

    return anomalies


def validate_account_type(account_type):

    anomalies = []

    allowed_types = [
        "checking",
        "savings",
        "current",
        "business"
    ]

    if not account_type:
        anomalies.append({
            "code": "INVALID_ACCOUNT_TYPE",
            "description": "Account type cannot be empty"
        })

    elif account_type not in allowed_types:
        anomalies.append({
            "code": "INVALID_ACCOUNT_TYPE",
            "description": f"Invalid account type: {account_type}"
        })

    return anomalies


def validate_balance(balance):

    anomalies = []

    try:
        balance = Decimal(balance)

        if not balance.is_finite():
            raise InvalidOperation

        if balance < 0:
            anomalies.append({
                "code": "NEGATIVE_BALANCE",
                "description": f"Account balance cannot be negative: {balance}"
            })

        if balance.as_tuple().exponent < -4:
            anomalies.append({
                "code": "EXCESS_DECIMAL_PLACES",
                "description": "Balance cannot have more than 4 decimal places"
            })

    except (InvalidOperation, ValueError, TypeError):
        anomalies.append({
            "code": "INVALID_BALANCE",
            "description": f"Invalid balance value: {balance}"
        })

    return anomalies

VALID_CURRENCIES = {
    "INR", "USD", "EUR", "GBP", "JPY",
    "AUD", "CAD", "CHF", "CNY", "SGD",
    "NZD", "AED", "SAR", "ZAR", "HKD"
}


def validate_currency(currency):

    anomalies = []

    if not currency:
        anomalies.append({
            "code": "INVALID_CURRENCY",
            "description": "Currency cannot be empty"
        })

    elif currency not in VALID_CURRENCIES:
        anomalies.append({
            "code": "INVALID_CURRENCY",
            "description": f"Unknown currency code: {currency}"
        })

    return anomalies



def validate_account_status(account_status):

    anomalies = []

    allowed_statuses = [
        "active",
        "inactive",
        "closed",
        "suspended"
    ]

    if not account_status:
        anomalies.append({
            "code": "INVALID_ACCOUNT_STATUS",
            "description": "Account status cannot be empty"
        })

    elif account_status not in allowed_statuses:
        anomalies.append({
            "code": "INVALID_ACCOUNT_STATUS",
            "description": f"Invalid account status: {account_status}"
        })

    return anomalies


def detect_duplicate_accounts(df):

    anomalies = []

    account_counts = df["account_number"].value_counts()

    duplicate_accounts = set(
        account_number
        for account_number, count in account_counts.items()
        if count > 1 and account_number.strip()
    )

    for index, row in df.iterrows():

        account_number = str(row["account_number"]).strip().upper()

        if account_number in duplicate_accounts:
            anomalies.append({
                "row_number": index + 2,
                "code": "DUPLICATE_ACCOUNT",
                "description": f"Duplicate account number: {account_number}"
            })

    return anomalies


def validate_account_row(row):

    anomalies = []

    anomalies.extend(
        validate_account_number(row["account_number"])
    )

    anomalies.extend(
        validate_account_holder(row["account_holder"])
    )

    anomalies.extend(
        validate_account_type(row["account_type"])
    )

    anomalies.extend(
        validate_balance(row["balance"])
    )

    anomalies.extend(
        validate_currency(row["currency"])
    )

    anomalies.extend(
        validate_account_status(row["account_status"])
    )

    anomalies.extend(
        validate_ifsc(row["ifsc_code"])
    )

    return anomalies


def validate_accounts_dataframe(df):

    all_anomalies = []

    # Check individual account fields
    for index, row in df.iterrows():

        row_anomalies = validate_account_row(row)

        for anomaly in row_anomalies:
            anomaly["row_number"] = index + 2

        all_anomalies.extend(row_anomalies)

    # Check duplicate account numbers
    duplicate_anomalies = detect_duplicate_accounts(df)

    all_anomalies.extend(duplicate_anomalies)

    return all_anomalies


def separate_valid_accounts(df, anomalies):

    invalid_rows = {
        anomaly["row_number"]
        for anomaly in anomalies
    }

    valid_accounts = []

    for index, row in df.iterrows():

        row_number = index + 2

        if row_number not in invalid_rows:
            valid_accounts.append(row.to_dict())

    return valid_accounts



def process_accounts_csv(file_path):

    # Step 1: Load and standardize CSV
    df = load_and_standardize_csv(file_path)

    # Step 2: Normalize account values
    for index, row in df.iterrows():
        df.loc[index] = normalize_account_row(row)

    # Step 3: Validate all accounts
    anomalies = validate_accounts_dataframe(df)

    # Step 4: Separate valid accounts
    valid_accounts = separate_valid_accounts(df, anomalies)

    return valid_accounts, anomalies