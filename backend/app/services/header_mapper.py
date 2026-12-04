
import re


ACCOUNT_HEADER_MAP = {
    "account_number": [
        "account number",
        "account_no",
        "account_number",
        "acct no",
        "acct number",
        "a/c number",
        "account id"
    ],

    "account_holder": [
        "account holder",
        "account holder name",
        "customer name",
        "holder name",
        "account name"
    ],

    "account_type": [
        "account type",
        "acct type",
        "type"
    ],

    "balance": [
        "balance",
        "account balance",
        "available balance",
        "current balance"
    ],

    "currency": [
        "currency",
        "currency code"
    ],

    "account_status": [
        "account status",
        "status",
        "acct status"
    ],

    "ifsc_code": [
        "ifsc",
        "ifsc code",
        "branch ifsc"
    ]
}


def normalize_header(header):
    header = str(header).strip().lower()

    # Remove spaces and special characters
    header = re.sub(r"[^a-z0-9]", "", header)

    return header


def standardize_account_headers(df):

    # Build reverse mapping:
    # normalized alias -> standard column name
    alias_map = {}

    for standard_name, aliases in ACCOUNT_HEADER_MAP.items():

        for alias in aliases:
            normalized_alias = normalize_header(alias)
            alias_map[normalized_alias] = standard_name

    column_mapping = {}

    for column in df.columns:

        normalized_column = normalize_header(column)

        if normalized_column in alias_map:
            standard_name = alias_map[normalized_column]

            if standard_name in column_mapping.values():
                raise ValueError(
                    f"Multiple CSV columns map to '{standard_name}'"
                )

            column_mapping[column] = standard_name

    df = df.rename(columns=column_mapping)

    required_columns = [
        "account_number",
        "account_holder",
        "balance",
        "currency"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return df
