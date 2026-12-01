# Portable project setup
from pathlib import Path
import os

script_folder = Path(__file__).resolve().parent
submission_folder = script_folder.parent
project_path = submission_folder.parent
input_path = submission_folder / 'input_data'

print("Project folder:", project_path)
print("Submission folder:", submission_folder)
print("Input folder:", input_path)

# Import pandas for data manipulation and analysis
import pandas as pd
from IPython.display import display
# Import os for handling file paths
import os

# Define the path of the input data folder

# Load SAP invoice data
sap = pd.read_csv(os.path.join(input_path, "ap_invoices_sap.csv"))

# Load Oracle invoice data
oracle = pd.read_csv(os.path.join(input_path, "ap_invoices_oracle.csv"))

# Load payment transaction data
payments = pd.read_csv(os.path.join(input_path, "ap_payments.csv"))

# Load supplier details from the vendor master
vendors = pd.read_csv(os.path.join(input_path, "vendor_master.csv"))

# Load company information and business segment mapping
companies = pd.read_csv(os.path.join(input_path, "company_codes.csv"))

# Load monthly foreign exchange rates
fx_rates = pd.read_csv(os.path.join(input_path, "fx_rates.csv"))

# Confirm that all six datasets have been loaded
print("All six files loaded!")

# Display the row count, column count, and first three records
# of each dataset to understand its structure before cleaning

for name, df in {
    "SAP": sap,
    "Oracle": oracle,
    "Payments": payments,
    "Vendors": vendors,
    "Companies": companies,
    "FX Rates": fx_rates
}.items():

 # Print the dataset name and its dimensions
    print(f"\n{name}: {df.shape}")
 # Display the first three rows for initial inspection
    display(df.head(3))

# Check the distribution of SAP document types
# to identify standard invoices and credit memos
print("SAP invoice types:")
print(sap["BLART"].value_counts(dropna=False))

# Check the distribution of Oracle invoice types
# to identify standard invoices and credit memos
print("\nOracle invoice types:")
print(oracle["INVOICE_TYPE"].value_counts(dropna=False))

# Display sample SAP credit memo amounts
# to check whether credit values are recorded as negative amounts
print("SAP credit memo amounts:")
display(sap.loc[sap["BLART"] == "KG", ["BLART", "WRBTR"]].head(10))

# Display sample Oracle credit memo amounts
# to check whether credit values are recorded as negative amounts
print("\nOracle credit memo amounts:")
display(oracle.loc[oracle["INVOICE_TYPE"] == "CREDIT", ["INVOICE_TYPE", "INVOICE_AMOUNT"]].head(10))

# Check the number of missing values in each column
# to identify data-quality issues before applying cleaning rules

datasets = {
    "SAP": sap,
    "Oracle": oracle,
    "Payments": payments,
    "Vendors": vendors,
    "Companies": companies,
    "FX Rates": fx_rates
}

# Loop through each dataset and display missing-value counts
for name, df in datasets.items():

    # Calculate missing values for every column
    missing_values = df.isnull().sum()

    # Display only columns that contain missing values
    print(f"\nMissing values in {name}:")
    print(missing_values[missing_values > 0])

# Inspect invoices with missing due dates or currencies.
# These fields affect KPI calculation and USD conversion,
# so we need to identify the exact records before deciding how to handle them.

# SAP: invoices with missing due date
sap_missing_due = sap[sap["NETDT"].isnull()]

print("\nSAP invoices with missing due dates:")
display(sap_missing_due[[
    "BUKRS", "BELNR", "GJAHR", "LIFNR",
    "XBLNR", "WRBTR", "WAERS", "NETDT"
]])

# SAP: invoices with missing currency
sap_missing_currency = sap[sap["WAERS"].isnull()]

print("\nSAP invoices with missing currency:")
display(sap_missing_currency[[
    "BUKRS", "BELNR", "GJAHR", "LIFNR",
    "XBLNR", "WRBTR", "WAERS", "NETDT"
]])

# Oracle: invoices with missing currency
oracle_missing_currency = oracle[
    oracle["INVOICE_CURRENCY_CODE"].isnull()
]

print("\nOracle invoices with missing currency:")
display(oracle_missing_currency[[
    "LEDGER_ENTITY", "INVOICE_ID", "SUPPLIER_NUM",
    "INVOICE_NUM", "INVOICE_AMOUNT",
    "INVOICE_CURRENCY_CODE", "DUE_DATE"
]])

# Check the data type of Oracle invoice amounts
print(oracle["INVOICE_AMOUNT"].dtype)

# Display the six invoices with missing currency
# to inspect their invoice amounts
display(oracle_missing_currency["INVOICE_AMOUNT"])

# Convert Oracle invoice amounts from text to numeric values.
# errors="coerce" converts any invalid value into NaN,
# allowing us to identify problematic records instead of crashing.

oracle["INVOICE_AMOUNT"] = pd.to_numeric(
    oracle["INVOICE_AMOUNT"],
    errors="coerce"
)

# Recreate the missing-currency subset after conversion
oracle_missing_currency = oracle[
    oracle["INVOICE_CURRENCY_CODE"].isnull()
]

# Calculate the total amount for Oracle invoices
# with missing currency
oracle_missing_currency_amount = oracle_missing_currency[
    "INVOICE_AMOUNT"
].sum()

print(
    "Oracle missing-currency amount:",
    oracle_missing_currency_amount
)

# Calculate the total raw invoice amount affected
# by missing currencies in SAP and Oracle.

sap_missing_currency_amount = pd.to_numeric(
    sap_missing_currency["WRBTR"],
    errors="coerce"
).sum()

total_missing_currency_amount = (
    sap_missing_currency_amount
    + oracle_missing_currency_amount
)

print(
    "Total amount affected by missing currencies:",
    total_missing_currency_amount
)

# Check for exact duplicate rows in each source dataset.
# This helps identify repeated records before combining invoices.

print("Exact duplicate rows in SAP:", sap.duplicated().sum())

print("Exact duplicate rows in Oracle:", oracle.duplicated().sum())

print("Exact duplicate rows in Payments:", payments.duplicated().sum())

print("Exact duplicate rows in Vendors:", vendors.duplicated().sum())

print("Exact duplicate rows in Companies:", companies.duplicated().sum())

print("Exact duplicate rows in FX Rates:", fx_rates.duplicated().sum())

# Inspect exact duplicate invoice and payment records.
# keep=False shows every row belonging to a duplicate group,
# so we can compare the original and repeated records.

# SAP duplicate invoice rows
sap_duplicates = sap[sap.duplicated(keep=False)]

print("SAP duplicate records:")
display(sap_duplicates.sort_values(
    by=["BUKRS", "BELNR", "GJAHR"]
))

# Oracle duplicate invoice rows
oracle_duplicates = oracle[oracle.duplicated(keep=False)]

print("Oracle duplicate records:")
display(oracle_duplicates.sort_values(
    by=["LEDGER_ENTITY", "INVOICE_ID"]
))

# Payment duplicate rows
payment_duplicates = payments[payments.duplicated(keep=False)]

print("Payment duplicate records:")
display(payment_duplicates.sort_values(
    by=["payment_id"]
))

# Create cleaned copies of the source datasets.
# We keep the original dataframes unchanged so the raw data
# remains available for audit and verification.

sap_clean = sap.drop_duplicates().copy()

oracle_clean = oracle.drop_duplicates().copy()

payments_clean = payments.drop_duplicates().copy()

vendors_clean = vendors.drop_duplicates().copy()

companies_clean = companies.drop_duplicates().copy()

fx_rates_clean = fx_rates.drop_duplicates().copy()


# Display row counts before and after exact duplicate removal.
# This confirms how many rows were removed from each dataset.

print("SAP:", len(sap), "->", len(sap_clean))

print("Oracle:", len(oracle), "->", len(oracle_clean))

print("Payments:", len(payments), "->", len(payments_clean))

print("Vendors:", len(vendors), "->", len(vendors_clean))

print("Companies:", len(companies), "->", len(companies_clean))

print("FX Rates:", len(fx_rates), "->", len(fx_rates_clean))

# Check whether invoice and payment identifiers are unique
# after removing exact duplicate rows.
# Repeated identifiers may indicate conflicting records
# that need further investigation.

# SAP invoice key: company code + document number + fiscal year
sap_key_duplicates = sap_clean.duplicated(
    subset=["BUKRS", "BELNR", "GJAHR"],
    keep=False
)

print(
    "SAP repeated invoice keys:",
    sap_key_duplicates.sum()
)

# Oracle invoice key: ledger entity + invoice ID
oracle_key_duplicates = oracle_clean.duplicated(
    subset=["LEDGER_ENTITY", "INVOICE_ID"],
    keep=False
)

print(
    "Oracle repeated invoice keys:",
    oracle_key_duplicates.sum()
)

# Payment key: payment ID
payment_key_duplicates = payments_clean.duplicated(
    subset=["payment_id"],
    keep=False
)

print(
    "Repeated payment IDs:",
    payment_key_duplicates.sum()
)

# Standardize SAP and Oracle invoice data into a common structure.
# This allows us to combine both ERP systems and analyze them together.

# -----------------------------
# 1. Prepare SAP invoice data
# -----------------------------

sap_standard = pd.DataFrame()

# Identify the source ERP system
sap_standard["source_erp"] = "SAP"

# Standardize company and invoice identifiers
sap_standard["company_code"] = sap_clean["BUKRS"].astype("string")
sap_standard["invoice_id"] = sap_clean["BELNR"].astype("string")
sap_standard["vendor_id"] = sap_clean["LIFNR"].astype("string")

# Supplier's invoice reference
sap_standard["invoice_number"] = sap_clean["XBLNR"].astype("string")

# Convert SAP dates stored as YYYYMMDD into proper dates
sap_standard["invoice_date"] = pd.to_datetime(
    sap_clean["BLDAT"].astype("Int64").astype("string"),
    format="%Y%m%d",
    errors="coerce"
)

sap_standard["posting_date"] = pd.to_datetime(
    sap_clean["BUDAT"].astype("Int64").astype("string"),
    format="%Y%m%d",
    errors="coerce"
)

sap_standard["due_date"] = pd.to_datetime(
    sap_clean["NETDT"].astype("Int64").astype("string"),
    format="%Y%m%d",
    errors="coerce"
)

# Standardize currency and invoice amount
sap_standard["currency"] = sap_clean["WAERS"].astype("string")
sap_standard["invoice_amount"] = pd.to_numeric(
    sap_clean["WRBTR"],
    errors="coerce"
)

# Convert SAP document types into understandable categories
sap_standard["invoice_type"] = sap_clean["BLART"].map({
    "RE": "STANDARD",
    "KG": "CREDIT"
})

# Standardize purchase order number
sap_standard["po_number"] = sap_clean["EBELN"].astype("string")


# -----------------------------
# 2. Prepare Oracle invoice data
# -----------------------------

oracle_standard = pd.DataFrame()

# Identify the source ERP system
oracle_standard["source_erp"] = "ORACLE"

# Standardize company and invoice identifiers
oracle_standard["company_code"] = oracle_clean[
    "LEDGER_ENTITY"
].astype("string")

oracle_standard["invoice_id"] = oracle_clean[
    "INVOICE_ID"
].astype("string")

oracle_standard["vendor_id"] = oracle_clean[
    "SUPPLIER_NUM"
].astype("string")

# Supplier's invoice reference
oracle_standard["invoice_number"] = oracle_clean[
    "INVOICE_NUM"
].astype("string")

# Convert Oracle date strings into proper dates
oracle_standard["invoice_date"] = pd.to_datetime(
    oracle_clean["INVOICE_DATE"],
    format="%d-%b-%Y",
    errors="coerce"
)

oracle_standard["posting_date"] = pd.to_datetime(
    oracle_clean["GL_DATE"],
    format="%d-%b-%Y",
    errors="coerce"
)

oracle_standard["due_date"] = pd.to_datetime(
    oracle_clean["DUE_DATE"],
    format="%d-%b-%Y",
    errors="coerce"
)

# Standardize currency and invoice amount
oracle_standard["currency"] = oracle_clean[
    "INVOICE_CURRENCY_CODE"
].astype("string")

oracle_standard["invoice_amount"] = pd.to_numeric(
    oracle_clean["INVOICE_AMOUNT"],
    errors="coerce"
)

# Standardize invoice type
oracle_standard["invoice_type"] = oracle_clean[
    "INVOICE_TYPE"
].astype("string")

# Standardize purchase order number
oracle_standard["po_number"] = oracle_clean[
    "PO_NUMBER"
].astype("string")


# -----------------------------
# 3. Combine both ERP datasets
# -----------------------------

# Both dataframes now have matching columns,
# so we can combine them row-wise.
invoices = pd.concat(
    [sap_standard, oracle_standard],
    ignore_index=True
)

# Display the resulting structure and row count
print("Combined invoice rows:", len(invoices))

print("Expected rows:", len(sap_clean) + len(oracle_clean))

print("Columns:")
print(invoices.columns.tolist())

display(invoices.head())

# Correct the ERP source labels after the combined dataframe exists.
# This identifies which system each invoice came from.

invoices.loc[
    invoices.index < len(sap_standard),
    "source_erp"
] = "SAP"

invoices.loc[
    invoices.index >= len(sap_standard),
    "source_erp"
] = "ORACLE"

# Verify the source labels
print(invoices["source_erp"].value_counts())

# Validate the standardized invoice dataset.
# These checks help confirm that the data conversion
# did not introduce unexpected missing values.

# Count invoices by type
print("Invoice types:")
print(invoices["invoice_type"].value_counts(dropna=False))

# Check missing dates
print("\nMissing invoice dates:")
print(invoices["invoice_date"].isnull().sum())

print("\nMissing posting dates:")
print(invoices["posting_date"].isnull().sum())

print("\nMissing due dates:")
print(invoices["due_date"].isnull().sum())

# Check missing invoice amounts
print("\nMissing invoice amounts:")
print(invoices["invoice_amount"].isnull().sum())

# Check missing currencies
print("\nMissing currencies:")
print(invoices["currency"].isnull().sum())

# Inspect invoices where the amount is missing.
missing_amounts = invoices[invoices["invoice_amount"].isnull()]

print("Rows with missing invoice amounts:", len(missing_amounts))

display(
    missing_amounts[
        ["source_erp", "company_code", "invoice_id",
         "invoice_number", "invoice_type", "currency"]
    ].head(20)
)

print("\nMissing amounts by ERP:")
print(missing_amounts["source_erp"].value_counts())

print("\nMissing amounts by invoice type:")
print(missing_amounts["invoice_type"].value_counts())

# Understand which currencies are affected by missing invoice amounts.
print(
    missing_amounts["currency"]
    .value_counts(dropna=False)
)

# Check whether invoices with missing amounts have payment records.
print("Payment columns:")
print(payments_clean.columns.tolist())

print("\nOracle columns:")
print(oracle_clean.columns.tolist())

# View Oracle payment records and compare their invoice references.
oracle_payments_sample = payments_clean[
    payments_clean["source_erp"] == "ORACLE"
]

display(
    oracle_payments_sample[
        ["source_erp", "company_code", "invoice_ref",
         "vendor_id", "amount_paid", "currency"]
    ].head(10)
)

print("\nSample Oracle invoice IDs:")
print(oracle_clean["INVOICE_ID"].head(10).tolist())

# Standardize Oracle identifiers to strings before matching.
oracle_match = oracle_clean.copy()
oracle_match["INVOICE_ID"] = oracle_match["INVOICE_ID"].astype("string")
oracle_match["LEDGER_ENTITY"] = oracle_match["LEDGER_ENTITY"].astype("string")
oracle_match["SUPPLIER_NUM"] = oracle_match["SUPPLIER_NUM"].astype("string")

oracle_payments_match = payments_clean[
    payments_clean["source_erp"] == "ORACLE"
].copy()

oracle_payments_match["invoice_ref"] = (
    oracle_payments_match["invoice_ref"].astype("string")
)
oracle_payments_match["company_code"] = (
    oracle_payments_match["company_code"].astype("string")
)
oracle_payments_match["vendor_id"] = (
    oracle_payments_match["vendor_id"].astype("string")
)

# Match payment records to Oracle invoices using all three identifiers.
oracle_payment_check = oracle_payments_match.merge(
    oracle_match,
    left_on=["company_code", "invoice_ref", "vendor_id"],
    right_on=["LEDGER_ENTITY", "INVOICE_ID", "SUPPLIER_NUM"],
    how="left",
    indicator=True
)

print("Oracle payment rows:", len(oracle_payments_match))
print("\nPayment match results:")
print(oracle_payment_check["_merge"].value_counts())

# Identify Oracle invoices with missing invoice amounts.
oracle_missing_amount_invoices = oracle[
    pd.to_numeric(
        oracle["INVOICE_AMOUNT"],
        errors="coerce"
    ).isna()
].copy()

# Convert Oracle invoice identifiers to strings.
oracle_missing_amount_invoices["INVOICE_ID"] = (
    oracle_missing_amount_invoices["INVOICE_ID"].astype("string")
)

oracle_missing_amount_invoices["LEDGER_ENTITY"] = (
    oracle_missing_amount_invoices["LEDGER_ENTITY"].astype("string")
)

oracle_missing_amount_invoices["SUPPLIER_NUM"] = (
    oracle_missing_amount_invoices["SUPPLIER_NUM"].astype("string")
)

# Match invoices with Oracle payment records.
missing_amount_payment_check = oracle_missing_amount_invoices.merge(
    oracle_payments_match,
    left_on=["LEDGER_ENTITY", "INVOICE_ID", "SUPPLIER_NUM"],
    right_on=["company_code", "invoice_ref", "vendor_id"],
    how="left",
    indicator=True
)

print("Invoices with missing amounts:",
      len(oracle_missing_amount_invoices))

print("\nPayment match status:")
print(missing_amount_payment_check["_merge"].value_counts())

print("\nInvoices with payment records:",
      missing_amount_payment_check["_merge"].eq("both").sum())

# Keep only records where a payment was matched.
matched_missing_amounts = missing_amount_payment_check[
    missing_amount_payment_check["_merge"] == "both"
]

# Count unique invoices that have payment records.
unique_paid_invoices = matched_missing_amounts[
    ["LEDGER_ENTITY", "INVOICE_ID", "SUPPLIER_NUM"]
].drop_duplicates()

print("Matched payment rows:",
      len(matched_missing_amounts))

print("Unique invoices with payment records:",
      len(unique_paid_invoices))

print("Unique invoices with no payment records:",
      366 - len(unique_paid_invoices))

# Summarize payments linked to invoices with missing amounts.
matched_missing_amounts = missing_amount_payment_check[
    missing_amount_payment_check["_merge"] == "both"
].copy()

matched_missing_amounts["amount_paid"] = pd.to_numeric(
    matched_missing_amounts["amount_paid"],
    errors="coerce"
)

payment_summary_missing_amounts = (
    matched_missing_amounts
    .groupby("currency", dropna=False)
    .agg(
        payment_rows=("payment_id", "count"),
        unique_invoices=("INVOICE_ID", "nunique"),
        total_paid=("amount_paid", "sum")
    )
    .reset_index()
)

display(payment_summary_missing_amounts)

# Create flags: 1 means the date is missing, 0 means it is present.
invoices["missing_invoice_date"] = invoices["invoice_date"].isna().astype(int)
invoices["missing_due_date"] = invoices["due_date"].isna().astype(int)

# Summarize date quality by ERP and invoice type.
date_quality = (
    invoices
    .groupby(["source_erp", "invoice_type"], dropna=False)
    .agg(
        invoice_rows=("invoice_id", "size"),
        missing_invoice_dates=("missing_invoice_date", "sum"),
        missing_due_dates=("missing_due_date", "sum")
    )
    .reset_index()
)

display(date_quality)

# Check currencies available in the FX table.
print("Currencies in FX table:")
print(fx_rates_clean["from_currency"].value_counts(dropna=False))

print("\nCurrencies in invoices:")
print(invoices["currency"].value_counts(dropna=False))

print("\nFX rate months:")
print(sorted(fx_rates_clean["rate_month"].astype(str).unique()))

print("\nDuplicate FX keys:")
print(
    fx_rates_clean.duplicated(
        subset=["rate_month", "from_currency", "to_currency"]
    ).sum()
)

# Find duplicate currency-month FX rate keys.
duplicate_fx = fx_rates_clean[
    fx_rates_clean.duplicated(
        subset=["rate_month", "from_currency", "to_currency"],
        keep=False
    )
].sort_values(
    ["from_currency", "rate_month"]
)

display(duplicate_fx)

# List the months where BRL exchange rates are available.
brl_months = (
    fx_rates_clean.loc[
        fx_rates_clean["from_currency"] == "BRL",
        "rate_month"
    ]
    .astype(str)
    .sort_values()
)

print("BRL rate months:")
print(brl_months.tolist())

# Create a working copy so the original standardized invoices remain unchanged.
invoices_fx = invoices.copy()

# Standardize known inconsistent currency labels.
invoices_fx["currency"] = (
    invoices_fx["currency"]
    .replace({
        "Euro": "EUR",
        "US$": "USD"
    })
)

print("Currency labels after standardization:")
print(invoices_fx["currency"].value_counts(dropna=False))

# Create invoice month in YYYY-MM format for FX matching.
invoices_fx["invoice_month"] = (
    invoices_fx["invoice_date"]
    .dt.strftime("%Y-%m")
)

display(
    invoices_fx[
        ["source_erp", "invoice_id", "invoice_date",
         "invoice_month", "currency", "invoice_amount"]
    ].head(10)
)

print("\nInvoices with missing invoice month:",
      invoices_fx["invoice_month"].isna().sum())

# Prepare a working FX lookup.
fx_lookup = fx_rates_clean.copy()

# Ensure both datasets use the same month format.
fx_lookup["rate_month"] = fx_lookup["rate_month"].astype("string")
invoices_fx["invoice_month"] = invoices_fx["invoice_month"].astype("string")

# Identify all rows belonging to duplicated FX keys.
duplicate_fx_mask = fx_lookup.duplicated(
    subset=["rate_month", "from_currency", "to_currency"],
    keep=False
)

# Remove conflicting keys from the lookup, not from the original FX data.
fx_lookup_valid = fx_lookup[~duplicate_fx_mask].copy()

print("Original FX rows:", len(fx_lookup))
print("Rows excluded due to duplicate FX key:", duplicate_fx_mask.sum())
print("Rows in valid FX lookup:", len(fx_lookup_valid))

print("\nDuplicate FX keys excluded:")
display(fx_lookup[duplicate_fx_mask])

# Merge the valid FX rates into invoices using invoice month and currency.
invoices_fx = invoices_fx.merge(
    fx_lookup_valid,
    left_on=["invoice_month", "currency"],
    right_on=["rate_month", "from_currency"],
    how="left",
    validate="many_to_one"
)

print("Invoice rows after FX merge:", len(invoices_fx))
print("Expected invoice rows:", 2988)

print("\nMissing FX rate rows:",
      invoices_fx["avg_rate"].isna().sum())

# Identify invoices that could not be matched to a valid FX rate
missing_fx = invoices_fx[invoices_fx["avg_rate"].isna()].copy()

print("Missing FX rows:", len(missing_fx))

print("\nMissing FX by currency:")
print(missing_fx["currency"].value_counts(dropna=False))

print("\nMissing FX by invoice month:")
print(missing_fx["invoice_month"].value_counts(dropna=False).sort_index())

# Summarize invoices with missing FX rates by currency and invoice month
missing_fx_summary = (
    missing_fx
    .groupby(["currency", "invoice_month"], dropna=False)
    .size()
    .reset_index(name="invoice_count")
    .sort_values(["currency", "invoice_month"], na_position="last")
)

print(missing_fx_summary.to_string(index=False))

# Convert invoice amounts to USD using the matched monthly FX rate
invoices_fx["invoice_amount_usd"] = (
    invoices_fx["invoice_amount"] * invoices_fx["avg_rate"]
)

# Check how many invoice amounts could be converted
print("Total invoice rows:", len(invoices_fx))

print(
    "Invoices with USD amount:",
    invoices_fx["invoice_amount_usd"].notna().sum()
)

print(
    "Invoices without USD amount:",
    invoices_fx["invoice_amount_usd"].isna().sum()
)

# Check why invoice USD amounts are missing
print("Missing USD amount:", invoices_fx["invoice_amount_usd"].isna().sum())

print("\nMissing invoice amount:")
print(invoices_fx["invoice_amount"].isna().sum())

print("\nMissing FX rate:")
print(invoices_fx["avg_rate"].isna().sum())

print("\nBoth invoice amount and FX rate missing:")
print(
    (
        invoices_fx["invoice_amount"].isna()
        & invoices_fx["avg_rate"].isna()
    ).sum()
)

print("\nInvoice amount present but FX rate missing:")
print(
    (
        invoices_fx["invoice_amount"].notna()
        & invoices_fx["avg_rate"].isna()
    ).sum()
)

print("\nFX rate present but invoice amount missing:")
print(
    (
        invoices_fx["invoice_amount"].isna()
        & invoices_fx["avg_rate"].notna()
    ).sum()
)

# Check whether USD invoices use an exchange rate of 1
usd_invoices = invoices_fx[invoices_fx["currency"] == "USD"]

print("USD invoice rows:", len(usd_invoices))

print("\nUSD exchange rate values:")
print(usd_invoices["avg_rate"].value_counts(dropna=False))

print("\nSample USD conversions:")
print(
    usd_invoices[
        ["invoice_amount", "avg_rate", "invoice_amount_usd"]
    ].head(5)
)

print(companies_clean.columns.tolist())

print(companies_clean.head())

# Attach business segment and region to each invoice
invoices_fx = invoices_fx.merge(
    companies_clean[
        ["company_code", "segment", "region"]
    ],
    on="company_code",
    how="left",
    validate="many_to_one"
)

print("Invoice rows after company mapping:", len(invoices_fx))
print("Expected invoice rows:", 2988)

print("\nMissing segment values:")
print(invoices_fx["segment"].isna().sum())

print("\nInvoices by segment:")
print(invoices_fx["segment"].value_counts(dropna=False))

# Find invoices whose company code did not match the company mapping
unmapped_companies = invoices_fx[
    invoices_fx["segment"].isna()
]

print("Invoices with missing segment:", len(unmapped_companies))

print("\nUnmapped company codes:")
print(
    unmapped_companies["company_code"]
    .value_counts(dropna=False)
)

print("\nDetails of these invoices:")
print(
    unmapped_companies[
        ["source_erp", "company_code", "invoice_id", "invoice_number"]
    ].to_string(index=False)
)

# Normalize company codes for matching without changing the original values
invoices_fx["company_code_norm"] = (
    invoices_fx["company_code"]
    .astype("string")
    .str.strip()
    .str.upper()
)

companies_clean["company_code_norm"] = (
    companies_clean["company_code"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Check the normalized codes for the three affected invoices
print(
    invoices_fx[
        invoices_fx["segment"].isna()
    ][
        ["company_code", "company_code_norm", "invoice_id"]
    ].to_string(index=False)
)

# Build a lookup using normalized company codes
company_lookup = (
    companies_clean
    .drop_duplicates("company_code_norm")
    .set_index("company_code_norm")[["segment", "region"]]
)

# Fill only missing segment/region values using exact normalized matches
missing_segment_mask = invoices_fx["segment"].isna()

invoices_fx.loc[missing_segment_mask, "segment"] = (
    invoices_fx.loc[missing_segment_mask, "company_code_norm"]
    .map(company_lookup["segment"])
)

invoices_fx.loc[missing_segment_mask, "region"] = (
    invoices_fx.loc[missing_segment_mask, "company_code_norm"]
    .map(company_lookup["region"])
)

print("Invoice rows:", len(invoices_fx))
print("Remaining missing segments:", invoices_fx["segment"].isna().sum())

print("\nRemaining unmapped company codes:")
print(
    invoices_fx.loc[
        invoices_fx["segment"].isna(),
        "company_code"
    ].value_counts(dropna=False)
)

# Inspect payment reference formats by ERP
print(
    payments_clean.groupby("source_erp")["invoice_ref"]
    .agg(["count", "nunique"])
)

print("\nSample SAP payment references:")
print(
    payments_clean.loc[
        payments_clean["source_erp"] == "SAP",
        ["company_code", "invoice_ref", "vendor_id", "amount_paid", "currency"]
    ].head(10).to_string(index=False)
)

# Prepare SAP invoices and SAP payments for matching
sap_invoice_match = invoices_fx[
    invoices_fx["source_erp"] == "SAP"
].copy()

sap_payment_match = payments_clean[
    payments_clean["source_erp"] == "SAP"
].copy()

# Normalize matching keys without changing the original columns
for df in [sap_invoice_match, sap_payment_match]:
    df["company_code_key"] = (
        df["company_code"].astype("string").str.strip().str.upper()
    )
    df["vendor_id_key"] = (
        df["vendor_id"].astype("string").str.strip()
    )

sap_invoice_match["invoice_id_key"] = (
    sap_invoice_match["invoice_id"].astype("string").str.strip()
)

sap_payment_match["invoice_ref_key"] = (
    sap_payment_match["invoice_ref"].astype("string").str.strip()
)

# Check whether the invoice-side matching key is unique
invoice_key_duplicates = sap_invoice_match.duplicated(
    subset=["company_code_key", "invoice_id_key", "vendor_id_key"]
).sum()

print("Duplicate SAP invoice matching keys:", invoice_key_duplicates)

# Match payments to invoices
sap_payment_test = sap_payment_match.merge(
    sap_invoice_match[
        ["company_code_key", "invoice_id_key", "vendor_id_key"]
    ],
    left_on=["company_code_key", "invoice_ref_key", "vendor_id_key"],
    right_on=["company_code_key", "invoice_id_key", "vendor_id_key"],
    how="left",
    indicator=True,
    validate="many_to_one"
)

print("\nSAP payment rows:", len(sap_payment_match))
print("Matched payment rows:", (sap_payment_test["_merge"] == "both").sum())
print("Unmatched payment rows:", (sap_payment_test["_merge"] == "left_only").sum())

print("\nMatch rate:")
print(
    round(
        (sap_payment_test["_merge"] == "both").mean() * 100,
        2
    ),
    "%"
)

print("\nSample unmatched SAP payment references:")
print(
    sap_payment_test.loc[
        sap_payment_test["_merge"] == "left_only",
        ["company_code", "invoice_ref", "vendor_id", "amount_paid", "currency"]
    ].head(10).to_string(index=False)
)

# Inspect unmatched SAP payment references against SAP invoice IDs
unmatched_sap = sap_payment_test[
    sap_payment_test["_merge"] == "left_only"
].copy()

for _, payment in unmatched_sap.iterrows():
    ref = str(payment["invoice_ref"]).strip()

    print("\nPayment reference:", ref)
    print("Payment company:", payment["company_code"])
    print("Payment vendor:", payment["vendor_id"])

    # Check whether this invoice ID exists anywhere in SAP
    possible_invoice = sap_invoice_match[
        sap_invoice_match["invoice_id_key"] == ref
    ]

    print("Invoice ID found anywhere in SAP:", len(possible_invoice))

    if len(possible_invoice) > 0:
        print(
            possible_invoice[
                ["company_code", "invoice_id", "vendor_id", "invoice_number"]
            ].to_string(index=False)
        )

print("Payments after exact duplicate removal:", len(payments_clean))

print("\nPayments by ERP:")
print(payments_clean["source_erp"].value_counts())

print("\nPayment columns:")
print(payments_clean.columns.tolist())

print("\nSample payment dates:")
print(payments_clean["payment_date"].head())

# Prepare invoice matching keys
invoice_match_base = invoices_fx.copy()

invoice_match_base["company_code_key"] = (
    invoice_match_base["company_code"]
    .astype("string").str.strip().str.upper()
)

invoice_match_base["invoice_id_key"] = (
    invoice_match_base["invoice_id"]
    .astype("string").str.strip()
)

invoice_match_base["vendor_id_key"] = (
    invoice_match_base["vendor_id"]
    .astype("string").str.strip()
)

# Prepare payment matching keys
payment_match_base = payments_clean.copy()

payment_match_base["company_code_key"] = (
    payment_match_base["company_code"]
    .astype("string").str.strip().str.upper()
)

payment_match_base["invoice_id_key"] = (
    payment_match_base["invoice_ref"]
    .astype("string").str.strip()
)

payment_match_base["vendor_id_key"] = (
    payment_match_base["vendor_id"]
    .astype("string").str.strip()
)

# Keep invoice details needed for payment analysis
invoice_key_table = invoice_match_base[
    [
        "source_erp",
        "company_code_key",
        "invoice_id_key",
        "vendor_id_key",
        "invoice_date",
        "due_date",
        "invoice_amount",
        "invoice_amount_usd",
        "invoice_type",
        "currency",
        "segment",
        "region"
    ]
].rename(columns={"currency": "invoice_currency"})

# Match each payment to one invoice
payment_matches = payment_match_base.merge(
    invoice_key_table,
    on=[
        "source_erp",
        "company_code_key",
        "invoice_id_key",
        "vendor_id_key"
    ],
    how="left",
    indicator=True,
    validate="many_to_one"
)

print("Payment rows:", len(payment_matches))
print("Expected payment rows:", len(payments_clean))

print("\nMatched payment rows:")
print((payment_matches["_merge"] == "both").sum())

print("\nUnmatched payment rows:")
print((payment_matches["_merge"] == "left_only").sum())

print("\nMatch status by ERP:")
print(
    payment_matches.groupby(
        ["source_erp", "_merge"],
        observed=False
    ).size()
)

# Keep only payments matched to an invoice for invoice-level aggregation
matched_payments = payment_matches[
    payment_matches["_merge"] == "both"
].copy()

# Convert payment dates to datetime and payment amounts to numeric
matched_payments["payment_date"] = pd.to_datetime(
    matched_payments["payment_date"],
    errors="coerce"
)

matched_payments["amount_paid"] = pd.to_numeric(
    matched_payments["amount_paid"],
    errors="coerce"
)

# Aggregate payment amounts by invoice key
payments_by_invoice = (
    matched_payments
    .groupby(
        [
            "source_erp",
            "company_code_key",
            "invoice_id_key",
            "vendor_id_key"
        ],
        as_index=False
    )
    .agg(
        total_payment_amount=("amount_paid", "sum"),
        payment_count=("payment_id", "nunique"),
        first_payment_date=("payment_date", "min"),
        last_payment_date=("payment_date", "max")
    )
)

print("Matched payment rows:", len(matched_payments))
print("Invoices with payment activity:", len(payments_by_invoice))

print("\nInvoices with multiple payment records:")
print((payments_by_invoice["payment_count"] > 1).sum())

print("\nSample aggregated payments:")
print(payments_by_invoice.head().to_string(index=False))

# Check payment date and currency quality before calculating payment status
matched_payments["payment_date"] = pd.to_datetime(
    matched_payments["payment_date"],
    errors="coerce"
)

print("Missing/invalid payment dates:",
      matched_payments["payment_date"].isna().sum())

print("\nPayments after 30 June 2026:",
      (matched_payments["payment_date"] > "2026-06-30").sum())

print("\nPayment currency vs invoice currency mismatches:")
print(
    (
        matched_payments["currency"].astype("string").str.strip().str.upper()
        != matched_payments["invoice_currency"].astype("string").str.strip().str.upper()
    ).sum()
)

print("\nPayment rows by currency:")
print(matched_payments["currency"].value_counts(dropna=False))

# Show payment records after the reporting cutoff
payments_after_cutoff = matched_payments[
    matched_payments["payment_date"] > "2026-06-30"
]

print("Payments after cutoff:")
print(
    payments_after_cutoff[
        ["payment_id", "company_code", "invoice_ref",
         "payment_date", "amount_paid", "currency"]
    ].to_string(index=False)
)

# Show payment rows where payment currency differs from invoice currency
currency_mismatches = matched_payments[
    matched_payments["currency"].astype("string").str.strip().str.upper()
    != matched_payments["invoice_currency"].astype("string").str.strip().str.upper()
]

print("\nCurrency mismatches:")
print(
    currency_mismatches[
        ["payment_id", "company_code", "invoice_ref",
         "amount_paid", "currency", "invoice_currency"]
    ].to_string(index=False)
)

# Inspect the invoices connected to the payment exceptions
exception_payment_ids = [
    "PY0002039", "PY0001156", "PY0001688", "PY0000209",
    "PY0000982", "PY0002298", "PY0000055", "PY0002466"
]

exception_details = matched_payments[
    matched_payments["payment_id"].isin(exception_payment_ids)
][
    [
        "payment_id",
        "company_code",
        "invoice_ref",
        "vendor_id",
        "payment_date",
        "amount_paid",
        "currency",
        "invoice_currency",
        "invoice_amount",
        "due_date"
    ]
]

print(exception_details.to_string(index=False))

# Prepare matched payments for reliable payment-status calculations
matched_payments["payment_date"] = pd.to_datetime(
    matched_payments["payment_date"],
    errors="coerce"
)

matched_payments["due_date"] = pd.to_datetime(
    matched_payments["due_date"],
    errors="coerce"
)

matched_payments["amount_paid"] = pd.to_numeric(
    matched_payments["amount_paid"],
    errors="coerce"
)

# Normalize currencies for comparison
matched_payments["payment_currency_key"] = (
    matched_payments["currency"]
    .astype("string")
    .str.strip()
    .str.upper()
)

matched_payments["invoice_currency_key"] = (
    matched_payments["invoice_currency"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Keep only payment rows valid for the reporting cutoff
valid_payment_mask = (
    matched_payments["payment_date"].notna()
    & (matched_payments["payment_date"] <= "2026-06-30")
    & (matched_payments["payment_currency_key"]
       == matched_payments["invoice_currency_key"])
    & matched_payments["amount_paid"].notna()
)

valid_payments = matched_payments[valid_payment_mask].copy()

print("Matched payment rows:", len(matched_payments))
print("Reliable payment rows:", len(valid_payments))
print("Excluded payment rows:", len(matched_payments) - len(valid_payments))

# Find payment rows excluded from reliable calculations
excluded_payments = matched_payments[~valid_payment_mask].copy()

print("Excluded payment rows:", len(excluded_payments))

print("\nExcluded rows by reason:")

print(
    "Payment date missing:",
    excluded_payments["payment_date"].isna().sum()
)

print(
    "Payment date after cutoff:",
    (excluded_payments["payment_date"] > "2026-06-30").sum()
)

print(
    "Currency mismatch:",
    (
        excluded_payments["payment_currency_key"]
        != excluded_payments["invoice_currency_key"]
    ).sum()
)

print(
    "Payment amount missing:",
    excluded_payments["amount_paid"].isna().sum()
)

display(excluded_payments[
    [
        "payment_id",
        "company_code",
        "invoice_ref",
        "payment_date",
        "amount_paid",
        "currency",
        "invoice_currency"
    ]
])

print("Matched payment rows:", len(matched_payments))
print("Valid mask length:", len(valid_payment_mask))
print("Valid rows in mask:", valid_payment_mask.sum())
print("Invalid rows in mask:", (~valid_payment_mask).sum())

print(
    "Duplicate index labels:",
    matched_payments.index.duplicated().sum()
)

print("Mask value counts:")
print(valid_payment_mask.value_counts(dropna=False))

print("\nMissing values in mask:")
print(valid_payment_mask.isna().sum())

print("\nRows with missing mask:")
display(
    matched_payments[valid_payment_mask.isna()][
        [
            "payment_id",
            "payment_date",
            "amount_paid",
            "payment_currency_key",
            "invoice_currency_key"
        ]
    ]
)

valid_payment_mask = (
    matched_payments["payment_date"].notna()
    & (matched_payments["payment_date"] <= "2026-06-30")
    & (
        matched_payments["payment_currency_key"]
        == matched_payments["invoice_currency_key"]
    ).fillna(False)
    & matched_payments["amount_paid"].notna()
)

valid_payments = matched_payments[valid_payment_mask].copy()

excluded_payments = matched_payments[~valid_payment_mask].copy()

print("Matched payment rows:", len(matched_payments))
print("Reliable payment rows:", len(valid_payments))
print("Excluded payment rows:", len(excluded_payments))

print("\nExcluded by category:")
print(
    "Payment after cutoff:",
    (excluded_payments["payment_date"] > "2026-06-30").sum()
)
print(
    "Currency mismatch:",
    (
        excluded_payments["payment_currency_key"]
        != excluded_payments["invoice_currency_key"]
    ).fillna(False).sum()
)
print(
    "Invoice currency missing:",
    excluded_payments["invoice_currency_key"].isna().sum()
)

# Aggregate reliable payments at invoice level

payment_key_cols = [
    "source_erp",
    "company_code_key",
    "invoice_id_key",
    "vendor_id_key"
]

payments_by_invoice = (
    valid_payments
    .groupby(payment_key_cols, dropna=False)
    .agg(
        total_paid=("amount_paid", "sum"),
        payment_count=("payment_id", "count"),
        first_payment_date=("payment_date", "min"),
        last_payment_date=("payment_date", "max")
    )
    .reset_index()
)

print("Reliable payment rows:", len(valid_payments))
print("Invoices with reliable payment activity:", len(payments_by_invoice))
print(
    "Invoices with multiple reliable payments:",
    (payments_by_invoice["payment_count"] > 1).sum()
)

display(payments_by_invoice.head())

# Calculate payment amounts paid on or before invoice due date

valid_payments["paid_by_due_date_amount"] = valid_payments[
    "amount_paid"
].where(
    valid_payments["due_date"].notna()
    & (
        valid_payments["payment_date"]
        <= valid_payments["due_date"]
    ),
    0
)

payment_timing_by_invoice = (
    valid_payments
    .groupby(payment_key_cols, dropna=False)
    .agg(
        total_paid_by_cutoff=("amount_paid", "sum"),
        paid_by_due_date_amount=(
            "paid_by_due_date_amount",
            "sum"
        )
    )
    .reset_index()
)

print(
    "Invoices with reliable payment activity:",
    len(payment_timing_by_invoice)
)

display(payment_timing_by_invoice.head())

print(invoices_fx.columns.tolist())

# Create matching keys in the full invoice dataset

invoices_fx["company_code_key"] = (
    invoices_fx["company_code_norm"]
    .astype("string")
    .str.strip()
    .str.upper()
)

invoices_fx["invoice_id_key"] = (
    invoices_fx["invoice_id"]
    .astype("string")
    .str.strip()
)

invoices_fx["vendor_id_key"] = (
    invoices_fx["vendor_id"]
    .astype("string")
    .str.strip()
)

# Merge payment totals onto all invoices
invoice_payment_status = invoices_fx.merge(
    payment_timing_by_invoice,
    on=payment_key_cols,
    how="left",
    validate="one_to_one"
)

# Invoices without payment activity should have zero paid
invoice_payment_status[
    ["total_paid_by_cutoff", "paid_by_due_date_amount"]
] = invoice_payment_status[
    ["total_paid_by_cutoff", "paid_by_due_date_amount"]
].fillna(0)

print("All invoices:", len(invoices_fx))
print("Invoices after payment merge:", len(invoice_payment_status))

print(
    "Invoices with reliable payment activity:",
    (invoice_payment_status["total_paid_by_cutoff"] > 0).sum()
)

print(
    "Invoices with no reliable payment activity:",
    (invoice_payment_status["total_paid_by_cutoff"] == 0).sum()
)

# Prepare invoices for the on-time payment KPI

invoice_payment_status["due_date"] = pd.to_datetime(
    invoice_payment_status["due_date"],
    errors="coerce"
)

invoice_payment_status["invoice_amount"] = pd.to_numeric(
    invoice_payment_status["invoice_amount"],
    errors="coerce"
)

# Select standard invoices due from Jan-Jun 2026
kpi_invoices = invoice_payment_status[
    (invoice_payment_status["invoice_type"] == "STANDARD")
    & (
        invoice_payment_status["due_date"]
        >= "2026-01-01"
    )
    & (
        invoice_payment_status["due_date"]
        < "2026-07-01"
    )
].copy()

# Flag invoices with missing amounts
kpi_invoices["missing_invoice_amount"] = (
    kpi_invoices["invoice_amount"].isna()
)

# An invoice is on time only if fully paid by its due date
kpi_invoices["paid_on_time"] = (
    kpi_invoices["invoice_amount"].notna()
    & (
        kpi_invoices["paid_by_due_date_amount"]
        >= kpi_invoices["invoice_amount"]
    )
)

# Create due-date month for monthly reporting
kpi_invoices["due_month"] = (
    kpi_invoices["due_date"].dt.strftime("%Y-%m")
)

print("KPI-eligible standard invoices:", len(kpi_invoices))
print(
    "Eligible invoices with missing amounts:",
    kpi_invoices["missing_invoice_amount"].sum()
)
print(
    "Confirmed fully paid on time:",
    kpi_invoices["paid_on_time"].sum()
)

print("\nInvoices by due month:")
display(
    kpi_invoices["due_month"]
    .value_counts()
    .sort_index()
)

# Calculate monthly on-time payment KPI

monthly_kpi = (
    kpi_invoices
    .groupby("due_month")
    .agg(
        invoices_due=("invoice_id", "count"),
        paid_on_time=("paid_on_time", "sum"),
        missing_amount_invoices=("missing_invoice_amount", "sum")
    )
    .reset_index()
)

monthly_kpi["on_time_payment_pct"] = (
    monthly_kpi["paid_on_time"]
    / monthly_kpi["invoices_due"]
    * 100
)

monthly_kpi["on_time_payment_pct"] = (
    monthly_kpi["on_time_payment_pct"].round(2)
)

display(monthly_kpi)

# Preserve invoices with missing segment as "Unknown"
kpi_invoices["segment_report"] = (
    kpi_invoices["segment"]
    .fillna("Unknown / unmapped")
)

# Calculate on-time KPI by month and business segment
segment_monthly_kpi = (
    kpi_invoices
    .groupby(
        ["due_month", "segment_report"],
        dropna=False
    )
    .agg(
        invoices_due=("invoice_id", "count"),
        paid_on_time=("paid_on_time", "sum"),
        missing_amount_invoices=("missing_invoice_amount", "sum")
    )
    .reset_index()
)

segment_monthly_kpi["on_time_payment_pct"] = (
    segment_monthly_kpi["paid_on_time"]
    / segment_monthly_kpi["invoices_due"]
    * 100
).round(2)

display(
    segment_monthly_kpi.sort_values(
        ["due_month", "segment_report"]
    )
)

# Overall on-time KPI by business segment (Jan-Jun 2026)

segment_kpi = (
    kpi_invoices
    .groupby("segment_report", dropna=False)
    .agg(
        invoices_due=("invoice_id", "count"),
        paid_on_time=("paid_on_time", "sum"),
        missing_amount_invoices=("missing_invoice_amount", "sum")
    )
    .reset_index()
)

segment_kpi["on_time_payment_pct"] = (
    segment_kpi["paid_on_time"]
    / segment_kpi["invoices_due"]
    * 100
).round(2)

segment_kpi = segment_kpi.sort_values(
    "on_time_payment_pct"
)

display(segment_kpi)

# Prepare standard invoices for duplicate screening

duplicate_screen = invoices_fx[
    invoices_fx["invoice_type"] == "STANDARD"
].copy()

duplicate_screen["invoice_number_norm"] = (
    duplicate_screen["invoice_number"]
    .astype("string")
    .str.upper()
    .str.strip()
    .str.replace(r"[^A-Z0-9]", "", regex=True)
)

duplicate_screen["vendor_id_key"] = (
    duplicate_screen["vendor_id"]
    .astype("string")
    .str.strip()
)

duplicate_screen["company_code_key"] = (
    duplicate_screen["company_code_norm"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Ignore blank invoice numbers for this matching pass
duplicate_screen = duplicate_screen[
    duplicate_screen["invoice_number_norm"].notna()
    & (duplicate_screen["invoice_number_norm"] != "")
].copy()

# Find repeated normalized invoice numbers within company and vendor
duplicate_groups = (
    duplicate_screen
    .groupby(
        [
            "company_code_key",
            "vendor_id_key",
            "invoice_number_norm"
        ],
        dropna=False
    )
    .agg(
        invoice_count=("invoice_id", "count"),
        invoice_ids=("invoice_id", list),
        source_systems=("source_erp", list),
        invoice_amounts=("invoice_amount", list),
        currencies=("currency", list),
        invoice_dates=("invoice_date", list)
    )
    .reset_index()
)

duplicate_groups = duplicate_groups[
    duplicate_groups["invoice_count"] > 1
].copy()

print("Standard invoices screened:", len(duplicate_screen))
print("Repeated normalized invoice-number groups:", len(duplicate_groups))

display(duplicate_groups.head(20))

from difflib import SequenceMatcher
from itertools import combinations

# Find near-duplicate invoice-number candidates
variation_candidates = []

for (company, vendor), group in duplicate_screen.groupby(
    ["company_code_key", "vendor_id_key"],
    dropna=False
):
    records = group.to_dict("records")

    for a, b in combinations(records, 2):
        num_a = a["invoice_number_norm"]
        num_b = b["invoice_number_norm"]

        # Skip exact normalized matches already found
        if num_a == num_b:
            continue

        similarity = SequenceMatcher(
            None, num_a, num_b
        ).ratio()

        # Flag high-similarity invoice numbers
        if similarity >= 0.85:
            variation_candidates.append({
                "company_code": company,
                "vendor_id": vendor,
                "invoice_id_1": a["invoice_id"],
                "invoice_id_2": b["invoice_id"],
                "invoice_number_1": a["invoice_number"],
                "invoice_number_2": b["invoice_number"],
                "similarity": round(similarity, 3),
                "amount_1": a["invoice_amount"],
                "amount_2": b["invoice_amount"],
                "currency_1": a["currency"],
                "currency_2": b["currency"],
                "date_1": a["invoice_date"],
                "date_2": b["invoice_date"]
            })

variation_candidates = pd.DataFrame(variation_candidates)

print(
    "Near-duplicate invoice-number candidates:",
    len(variation_candidates)
)

if len(variation_candidates) > 0:
    display(
        variation_candidates.sort_values(
            ["similarity", "company_code"],
            ascending=[False, True]
        )
    )

# Recreate payment timing summary with payment count

payment_timing_by_invoice = (
    valid_payments
    .groupby(payment_key_cols, dropna=False)
    .agg(
        total_paid_by_cutoff=("amount_paid", "sum"),
        paid_by_due_date_amount=(
            "paid_by_due_date_amount",
            "sum"
        ),
        payment_count=("payment_id", "count")
    )
    .reset_index()
)

print("Columns:", payment_timing_by_invoice.columns.tolist())
print("Invoices with reliable payment activity:",
      len(payment_timing_by_invoice))

# Collect invoice IDs from exact duplicate groups
exact_duplicate_ids = set()

for ids in duplicate_groups["invoice_ids"]:
    exact_duplicate_ids.update(ids)

# Add invoice IDs from near-duplicate candidates
near_duplicate_ids = set()

if len(variation_candidates) > 0:
    near_duplicate_ids.update(
        variation_candidates["invoice_id_1"]
    )
    near_duplicate_ids.update(
        variation_candidates["invoice_id_2"]
    )

candidate_invoice_ids = (
    exact_duplicate_ids | near_duplicate_ids
)

# Get invoice details for all duplicate candidates
duplicate_detail = duplicate_screen[
    duplicate_screen["invoice_id"].isin(
        candidate_invoice_ids
    )
].copy()

# Prepare keys for payment-status merge
duplicate_detail["invoice_id_key"] = (
    duplicate_detail["invoice_id"]
    .astype("string")
    .str.strip()
)

# Merge reliable payment totals
duplicate_detail = duplicate_detail.merge(
    payment_timing_by_invoice,
    on=payment_key_cols,
    how="left",
    validate="one_to_one"
)

duplicate_detail["total_paid_by_cutoff"] = (
    duplicate_detail["total_paid_by_cutoff"].fillna(0)
)

duplicate_detail["payment_count"] = (
    duplicate_detail["payment_count"].fillna(0)
)

duplicate_detail["appears_fully_paid"] = (
    duplicate_detail["invoice_amount"].notna()
    & (
        duplicate_detail["total_paid_by_cutoff"]
        >= duplicate_detail["invoice_amount"]
    )
)

print("Unique candidate invoice records:", len(duplicate_detail))
print(
    "Candidate invoices with reliable payment activity:",
    (duplicate_detail["payment_count"] > 0).sum()
)
print(
    "Candidate invoices appearing fully paid:",
    duplicate_detail["appears_fully_paid"].sum()
)

display(
    duplicate_detail[
        [
            "company_code_key",
            "vendor_id_key",
            "invoice_id",
            "invoice_number",
            "invoice_date",
            "invoice_amount",
            "currency",
            "invoice_amount_usd",
            "total_paid_by_cutoff",
            "payment_count",
            "appears_fully_paid"
        ]
    ].sort_values(
        ["company_code_key", "vendor_id_key", "invoice_number"]
    )
)

# Summarize exact normalized duplicate groups

exact_duplicate_summary = (
    duplicate_detail[
        duplicate_detail["invoice_number_norm"].isin(
            duplicate_groups["invoice_number_norm"]
        )
    ]
    .groupby(
        [
            "company_code_key",
            "vendor_id_key",
            "invoice_number_norm"
        ],
        dropna=False
    )
    .agg(
        invoice_count=("invoice_id", "count"),
        invoices_with_payment=("payment_count", lambda x: (x > 0).sum()),
        invoices_appearing_fully_paid=("appears_fully_paid", "sum"),
        total_invoice_usd=("invoice_amount_usd", "sum"),
        missing_usd_amounts=("invoice_amount_usd", lambda x: x.isna().sum())
    )
    .reset_index()
)

# Potential duplicate exposure:
# group USD total minus one invoice amount (the largest known amount)
exact_duplicate_summary["potential_duplicate_exposure_usd"] = (
    exact_duplicate_summary["total_invoice_usd"]
    - exact_duplicate_summary.groupby(
        ["company_code_key", "vendor_id_key", "invoice_number_norm"],
        dropna=False
    )["total_invoice_usd"].transform("max")
)

exact_duplicate_summary["exposure_incomplete"] = (
    exact_duplicate_summary["missing_usd_amounts"] > 0
)

print("Exact duplicate groups:", len(exact_duplicate_summary))
print(
    "Invoice records in exact duplicate groups:",
    exact_duplicate_summary["invoice_count"].sum()
)
print(
    "Invoices with payment activity:",
    exact_duplicate_summary["invoices_with_payment"].sum()
)
print(
    "Invoices appearing fully paid:",
    exact_duplicate_summary["invoices_appearing_fully_paid"].sum()
)

display(exact_duplicate_summary)

exact_keys = [
    "company_code_key",
    "vendor_id_key",
    "invoice_number_norm"
]

# Keep only records belonging to the exact duplicate groups
exact_rows = duplicate_detail.merge(
    duplicate_groups[exact_keys].drop_duplicates(),
    on=exact_keys,
    how="inner",
    validate="many_to_one"
)

# Calculate exposure from individual invoice amounts
exact_duplicate_summary = (
    exact_rows
    .groupby(exact_keys, dropna=False)
    .agg(
        invoice_count=("invoice_id", "count"),
        invoices_with_payment=(
            "payment_count",
            lambda x: (x > 0).sum()
        ),
        invoices_appearing_fully_paid=(
            "appears_fully_paid",
            "sum"
        ),
        total_known_invoice_usd=(
            "invoice_amount_usd",
            "sum"
        ),
        largest_known_invoice_usd=(
            "invoice_amount_usd",
            "max"
        ),
        missing_usd_amounts=(
            "invoice_amount_usd",
            lambda x: x.isna().sum()
        )
    )
    .reset_index()
)

# Known excess: amount beyond the largest known invoice in the group
exact_duplicate_summary["known_excess_usd"] = (
    exact_duplicate_summary["total_known_invoice_usd"]
    - exact_duplicate_summary["largest_known_invoice_usd"]
)

exact_duplicate_summary["exposure_incomplete"] = (
    exact_duplicate_summary["missing_usd_amounts"] > 0
)

print("Exact duplicate groups:", len(exact_duplicate_summary))
print(
    "Invoice records:",
    exact_duplicate_summary["invoice_count"].sum()
)
print(
    "Invoices with payment activity:",
    exact_duplicate_summary["invoices_with_payment"].sum()
)
print(
    "Invoices appearing fully paid:",
    exact_duplicate_summary[
        "invoices_appearing_fully_paid"
    ].sum()
)
print(
    "Known excess USD:",
    round(exact_duplicate_summary["known_excess_usd"].sum(), 2)
)
print(
    "Groups with incomplete exposure:",
    exact_duplicate_summary["exposure_incomplete"].sum()
)

display(exact_duplicate_summary)

[name for name in globals()
 if any(word in name.lower()
        for word in ["near", "similar", "pair"])]

print(type(near_duplicate_ids))
print(near_duplicate_ids)

near_rows = duplicate_detail[
    duplicate_detail["invoice_id"].astype("string").isin(
        near_duplicate_ids
    )
].copy()

near_rows = near_rows.sort_values(
    ["company_code_key", "vendor_id_key", "invoice_number"]
)

display(
    near_rows[
        [
            "company_code_key",
            "vendor_id_key",
            "invoice_id",
            "invoice_number",
            "invoice_amount_usd",
            "payment_count",
            "total_paid_by_cutoff",
            "appears_fully_paid"
        ]
    ]
)

near_pair_map = {
    "BR01_100142": ["881158", "881078"],
    "IE01_100037": ["5100000978", "5100001823"],
    "US01_100106": ["5100000387", "5100001819"]
}

near_rows["pair_id"] = near_rows["invoice_id"].astype("string").map(
    {
        invoice_id: pair_id
        for pair_id, invoice_ids in near_pair_map.items()
        for invoice_id in invoice_ids
    }
)

near_duplicate_summary = (
    near_rows
    .groupby("pair_id", dropna=False)
    .agg(
        invoice_count=("invoice_id", "count"),
        invoices_with_payment=("payment_count", lambda x: (x > 0).sum()),
        invoices_appearing_fully_paid=("appears_fully_paid", "sum"),
        total_known_invoice_usd=("invoice_amount_usd", "sum"),
        largest_known_invoice_usd=("invoice_amount_usd", "max"),
        missing_usd_amounts=("invoice_amount_usd", lambda x: x.isna().sum())
    )
    .reset_index()
)

near_duplicate_summary["known_excess_usd"] = (
    near_duplicate_summary["total_known_invoice_usd"]
    - near_duplicate_summary["largest_known_invoice_usd"]
)

near_duplicate_summary["exposure_incomplete"] = (
    near_duplicate_summary["missing_usd_amounts"] > 0
)

print("Near-duplicate pairs:", len(near_duplicate_summary))
print("Invoice records:", near_duplicate_summary["invoice_count"].sum())
print(
    "Known excess USD:",
    round(near_duplicate_summary["known_excess_usd"].sum(), 2)
)
print(
    "Groups with incomplete exposure:",
    near_duplicate_summary["exposure_incomplete"].sum()
)

display(near_duplicate_summary)

combined_duplicate_summary = pd.DataFrame({
    "metric": [
        "Exact duplicate groups",
        "Near-duplicate pairs",
        "Total candidate groups",
        "Candidate invoice records",
        "Invoices with payment activity",
        "Invoices appearing fully paid",
        "Known excess USD exposure",
        "Groups with incomplete exposure"
    ],
    "value": [
        len(exact_duplicate_summary),
        len(near_duplicate_summary),
        len(exact_duplicate_summary) + len(near_duplicate_summary),
        exact_duplicate_summary["invoice_count"].sum()
        + near_duplicate_summary["invoice_count"].sum(),
        exact_duplicate_summary["invoices_with_payment"].sum()
        + near_duplicate_summary["invoices_with_payment"].sum(),
        exact_duplicate_summary["invoices_appearing_fully_paid"].sum()
        + near_duplicate_summary["invoices_appearing_fully_paid"].sum(),
        round(
            exact_duplicate_summary["known_excess_usd"].sum()
            + near_duplicate_summary["known_excess_usd"].sum(),
            2
        ),
        exact_duplicate_summary["exposure_incomplete"].sum()
        + near_duplicate_summary["exposure_incomplete"].sum()
    ]
})

display(combined_duplicate_summary)

duplicate_output_path = str(submission_folder / "duplicate_analysis.xlsx")

with pd.ExcelWriter(
    duplicate_output_path,
    engine="openpyxl"
) as writer:

    combined_duplicate_summary.to_excel(
        writer,
        sheet_name="Duplicate Summary",
        index=False
    )

    exact_duplicate_summary.to_excel(
        writer,
        sheet_name="Exact Duplicates",
        index=False
    )

    near_duplicate_summary.to_excel(
        writer,
        sheet_name="Near Duplicates",
        index=False
    )

    duplicate_detail.to_excel(
        writer,
        sheet_name="Candidate Invoice Details",
        index=False
    )

print("Duplicate analysis saved:", duplicate_output_path)

print(segment_monthly_kpi.columns.tolist())
display(segment_monthly_kpi.head())

vehicle_kpi = segment_monthly_kpi[
    segment_monthly_kpi["segment_report"].eq("Vehicle")
].copy()

display(
    vehicle_kpi[
        [
            "due_month",
            "segment_report",
            "invoices_due",
            "paid_on_time",
            "missing_amount_invoices",
            "on_time_payment_pct"
        ]
    ].sort_values("due_month")
)

vehicle_summary = vehicle_kpi[
    [
        "invoices_due",
        "paid_on_time",
        "missing_amount_invoices"
    ]
].sum().to_frame().T

vehicle_summary.columns = [
    "total_invoices_due",
    "total_paid_on_time",
    "invoices_missing_amount"
]

vehicle_summary["overall_on_time_pct"] = (
    vehicle_summary["total_paid_on_time"]
    / vehicle_summary["total_invoices_due"]
    * 100
)

vehicle_summary["missing_amount_pct"] = (
    vehicle_summary["invoices_missing_amount"]
    / vehicle_summary["total_invoices_due"]
    * 100
)

display(vehicle_summary.round(2))

print(duplicate_detail.columns.tolist())

# Exact duplicate candidate records
exact_rows = duplicate_detail.merge(
    duplicate_groups[
        [
            "company_code_key",
            "vendor_id_key",
            "invoice_number_norm"
        ]
    ].drop_duplicates(),
    on=[
        "company_code_key",
        "vendor_id_key",
        "invoice_number_norm"
    ],
    how="inner",
    validate="many_to_one"
)

# Combine exact and near-duplicate candidate records
all_duplicate_candidates = pd.concat(
    [exact_rows, near_rows],
    ignore_index=True
).drop_duplicates(
    subset=["source_erp", "company_code_key", "invoice_id_key"]
)

# Candidate records by segment
duplicate_candidates_by_segment = (
    all_duplicate_candidates
    .groupby("segment", dropna=False)
    .agg(
        candidate_invoice_records=("invoice_id", "count"),
        invoices_with_payment=("payment_count", lambda x: (x > 0).sum()),
        invoices_appearing_fully_paid=("appears_fully_paid", "sum"),
        candidate_usd=("invoice_amount_usd", "sum")
    )
    .reset_index()
)

display(duplicate_candidates_by_segment)

vehicle_duplicate_candidates = all_duplicate_candidates[
    all_duplicate_candidates["segment"].eq("Vehicle")
].copy()

display(
    vehicle_duplicate_candidates[
        [
            "source_erp",
            "company_code_key",
            "vendor_id_key",
            "invoice_id",
            "invoice_number",
            "invoice_amount_usd",
            "payment_count",
            "total_paid_by_cutoff",
            "appears_fully_paid"
        ]
    ].sort_values(
        ["company_code_key", "vendor_id_key", "invoice_number"]
    )
)

with pd.ExcelWriter(
    str(submission_folder / "duplicate_analysis.xlsx"),
    engine="openpyxl"
) as writer:

    combined_duplicate_summary.to_excel(
        writer,
        sheet_name="Duplicate Summary",
        index=False
    )

    exact_duplicate_summary.to_excel(
        writer,
        sheet_name="Exact Duplicates",
        index=False
    )

    near_duplicate_summary.to_excel(
        writer,
        sheet_name="Near Duplicates",
        index=False
    )

    duplicate_detail.to_excel(
        writer,
        sheet_name="Candidate Invoice Details",
        index=False
    )

    vehicle_duplicate_candidates.to_excel(
        writer,
        sheet_name="Vehicle Review",
        index=False
    )

print("Updated duplicate analysis saved.")

from pathlib import Path

project_path = submission_folder.parent

for file_path in project_path.rglob("Case_A_Results.xlsx"):
    print(file_path)

from openpyxl import load_workbook

template_path = str(submission_folder / "Case_A_Results.xlsx")

wb = load_workbook(template_path)

print("Workbook sheets:")
print(wb.sheetnames)

for ws in wb.worksheets:
    print(f"\nSheet: {ws.title}")
    print("Dimensions:", ws.max_row, "rows ×", ws.max_column, "columns")

    for row in ws.iter_rows(min_row=1, max_row=min(8, ws.max_row),
                             values_only=True):
        print(row)

for sheet_name in ["Submission", "AI Declaration"]:
    ws = wb[sheet_name]

    print(f"\n--- {sheet_name} ---")

    for row in ws.iter_rows():
        values = [
            f"{cell.coordinate}: {cell.value}"
            for cell in row
            if cell.value is not None
        ]

        if values:
            print(" | ".join(values))


from openpyxl import load_workbook

template_path = str(submission_folder / "Case_A_Results.xlsx")

wb = load_workbook(template_path)
ws = wb["Submission"]

# Candidate details
ws["D5"] = "Janhvi Rajesh Mishra"
ws["D6"] = "2026-12-01"
ws["D7"] = "A"

# Recommendation
ws["D10"] = "Do not move Vehicle directly to the central payment run yet."

ws["D11"] = (
    "Vehicle's on-time payment rate is 44.63% for invoices due Jan-Jun 2026. "
    "Data-quality gaps and duplicate-invoice candidates require review before centralization."
)

ws["D12"] = (
    "Vehicle had 363 standard invoices due in the period, with 162 confirmed "
    "paid in full by the due date. 116 invoices have missing invoice amounts. "
    "The duplicate screen identified 4 Vehicle candidate groups; two groups "
    "have a preliminary known excess estimate of $37,898.08, while two groups "
    "remain incomplete due to missing USD amounts. These are screening results, "
    "not confirmed duplicate losses. Remediate and validate before a controlled pilot."
)

print("Header and recommendation entered.")



ws = wb["Submission"]

# Key numbers: Number, What it shows, Calculation, Source
key_numbers = [
    (
        "44.63%",
        "Vehicle on-time payment rate",
        "162 invoices paid in full by due date / 363 invoices due",
        "On-Time Payment %"
    ),
    (
        "363",
        "Vehicle standard invoices due Jan-Jun 2026",
        "Count of standard invoices with due dates in Jan-Jun 2026",
        "On-Time Payment %"
    ),
    (
        "116",
        "Vehicle invoices with missing invoice amounts",
        "Count of Vehicle KPI invoices with missing invoice amount",
        "Data Quality"
    ),
    (
        "4 groups",
        "Vehicle duplicate-invoice candidate groups",
        "2 exact and 2 near/exact candidate groups identified for review",
        "Vehicle Review"
    ),
    (
        "$37,898.08",
        "Preliminary known excess estimate for 2 complete Vehicle groups",
        "Known USD amount from the two complete candidate groups; not confirmed loss",
        "Vehicle Review"
    )
]

for row_num, item in zip(range(17, 22), key_numbers):
    number, what, calculation, source = item
    ws[f"C{row_num}"] = number
    ws[f"D{row_num}"] = what
    ws[f"E{row_num}"] = calculation
    ws[f"F{row_num}"] = source

# Actions
actions = [
    (
        "Review duplicate candidates and confirm whether invoices/payments are truly duplicated",
        "AP Operations",
        "Before centralization",
        "Candidate matches are not confirmed duplicate losses"
    ),
    (
        "Resolve missing invoice amounts and supporting invoice records",
        "AP / ERP Data Owners",
        "Before pilot",
        "116 Vehicle KPI invoices have missing amounts"
    ),
    (
        "Investigate unmatched payments and currency/date exceptions",
        "AP / Finance Data Team",
        "Before pilot",
        "Exceptions can distort payment status and reconciliation"
    ),
    (
        "Validate Vehicle supplier, company, and due-date master data",
        "Master Data Team",
        "Before pilot",
        "Reliable payment processing depends on complete, consistent data"
    ),
    (
        "Run a controlled Vehicle pilot with exception monitoring",
        "AP Leader / Payment Operations",
        "After remediation",
        "Test control effectiveness before wider centralization"
    )
]

for row_num, item in zip(range(26, 31), actions):
    action, owner, when, why = item
    ws[f"C{row_num}"] = action
    ws[f"D{row_num}"] = owner
    ws[f"E{row_num}"] = when
    ws[f"F{row_num}"] = why

print("Key numbers and action plan entered.")



ws = wb["Submission"]

data_quality = [
    (
        "Raw source files: exact duplicate rows",
        "SAP 25; Oracle 10; Payments 15",
        "Fix in working copies; preserve raw files",
        "Exact duplicate rows were removed from analysis copies only."
    ),
    (
        "FX rates: duplicate/conflicting key",
        "EUR/USD, March 2026; 2 conflicting rows",
        "Reject both rows from FX lookup; flag",
        "Conflicting rates cannot be selected arbitrarily."
    ),
    (
        "FX rates: missing conversion rate",
        "BRL/USD May 2026; 25 invoice rows affected in the missing-FX category",
        "Flag",
        "No valid rate was available; USD conversion was not guessed."
    ),
    (
        "Invoices: missing invoice amounts",
        "366 invoice rows",
        "Keep and flag",
        "Amounts are required for USD exposure and full-payment validation."
    ),
    (
        "Invoices: missing invoice dates",
        "15 invoice rows",
        "Keep and flag",
        "Invoice-month FX rate cannot be reliably assigned."
    ),
    (
        "Invoices: missing due dates",
        "20 invoice rows",
        "Keep and flag",
        "Cannot assign these invoices to a due-date KPI month."
    ),
    (
        "Invoices: missing currencies",
        "12 invoice rows",
        "Keep and flag",
        "Cannot reliably convert local amounts or validate payment currency."
    ),
    (
        "Payments: invalid future payment dates",
        "4 payment rows dated in 2062",
        "Exclude from reliable cutoff calculations; retain and flag",
        "Dates are beyond the 30-Jun-2026 analysis cutoff and appear invalid."
    ),
    (
        "Payments: payment/invoice currency mismatches",
        "4 matched payment rows",
        "Exclude from reliable calculations; investigate",
        "Payment amounts cannot safely be compared with invoice amounts across currencies."
    ),
    (
        "Payments: missing invoice currency",
        "7 matched payment rows",
        "Exclude from reliable calculations; flag",
        "Currency validation is not possible without the invoice currency."
    ),
    (
        "Payments: unmatched payment records",
        "12 payment rows",
        "Keep in exception report; investigate",
        "No reliable invoice match was established using the matching keys."
    ),
    (
        "Company mapping: unresolved company codes",
        "2 invoice records; 2 due-period invoices have Unknown segment",
        "Keep and flag as Unknown",
        "Company codes US1 and XX99 could not be confidently mapped; do not guess."
    )
]

for row_num, item in zip(range(37, 49), data_quality):
    issue, affected, decision, reason = item
    ws[f"C{row_num}"] = issue
    ws[f"D{row_num}"] = affected
    ws[f"E{row_num}"] = decision
    ws[f"F{row_num}"] = reason

print("Data-quality findings entered.")



ws = wb["Submission"]

etl_rows = [
    (
        "clean_sap_invoices",
        "One cleaned SAP invoice record",
        "1,855 -> 1,830 loaded / 25 exact duplicates removed from working copy",
        "1,830 + 25 = 1,855 raw SAP rows"
    ),
    (
        "clean_oracle_invoices",
        "One cleaned Oracle invoice record",
        "1,168 -> 1,158 loaded / 10 exact duplicates removed from working copy",
        "1,158 + 10 = 1,168 raw Oracle rows"
    ),
    (
        "fact_invoices",
        "One invoice record across SAP and Oracle",
        "2,988 combined invoice rows preserved",
        "1,830 SAP + 1,158 Oracle = 2,988"
    ),
    (
        "fx_lookup",
        "One valid currency/month conversion rate",
        "72 FX rows -> 70 valid / 2 conflicting EUR-USD March rows excluded",
        "Conflicting key excluded; missing rates flagged on invoice records"
    ),
    (
        "matched_payments",
        "One payment matched to invoice using source/company/invoice/vendor keys",
        "2,570 clean payments -> 2,558 matched / 12 unmatched",
        "2,558 + 12 = 2,570"
    ),
    (
        "reliable_payment_activity",
        "One reliable matched payment row",
        "2,558 matched -> 2,543 reliable / 15 excluded from reliable calculations",
        "2,543 + 15 = 2,558; excluded rows retained for exception review"
    )
]

for row_num, item in zip(range(54, 60), etl_rows):
    target, grain, counts, check = item
    ws[f"C{row_num}"] = target
    ws[f"D{row_num}"] = grain
    ws[f"E{row_num}"] = counts
    ws[f"F{row_num}"] = check

ws["D61"] = "python code/run_case_a.py"
ws["D62"] = (
    "Raw files are preserved. ETL uses cleaned working copies, normalized join keys, "
    "a validated FX lookup, and invoice-level payment aggregation. Exceptions are "
    "retained separately. Reconciliation checks confirm source-to-clean counts, "
    "payment matched/unmatched counts, and invoice row preservation. Outputs are "
    "generated from the input files without manual raw-data edits."
)

print("ETL pipeline and design notes entered.")


import pandas as pd

for name, obj in list(globals().items()):
    if isinstance(obj, pd.DataFrame):
        print(f"{name}: {obj.shape}")


dataframes_to_check = {
    "monthly_kpi": monthly_kpi,
    "segment_monthly_kpi": segment_monthly_kpi,
    "combined_duplicate_summary": combined_duplicate_summary,
    "vehicle_duplicate_candidates": vehicle_duplicate_candidates
}

for name, df in dataframes_to_check.items():
    print(f"\n--- {name} ---")
    print("Rows:", len(df))
    print("Columns:", df.columns.tolist())
    display(df.head(3))



from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

# Helper to write a dataframe into an existing worksheet
def write_dataframe(ws, df, start_row, start_col=2, table_name=None):
    # Write headers
    for col_idx, column in enumerate(df.columns, start=start_col):
        cell = ws.cell(row=start_row, column=col_idx, value=str(column))
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="D9EAF7")

    # Write data
    for row_idx, row in enumerate(df.itertuples(index=False, name=None),
                                  start=start_row + 1):
        for col_idx, value in enumerate(row, start=start_col):
            if pd.isna(value):
                value = None
            elif hasattr(value, "item"):
                value = value.item()
            ws.cell(row=row_idx, column=col_idx, value=value)

    # Add Excel table when data exists
    if table_name and len(df) > 0:
        end_row = start_row + len(df)
        end_col = start_col + len(df.columns) - 1
        ref = (
            f"{get_column_letter(start_col)}{start_row}:"
            f"{get_column_letter(end_col)}{end_row}"
        )

        tab = Table(displayName=table_name, ref=ref)
        style = TableStyleInfo(
            name="TableStyleMedium2",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )
        tab.tableStyleInfo = style

        # Remove an existing table with the same name before recreating it
        if table_name in ws.tables:
            del ws.tables[table_name]

        ws.add_table(tab)

# On-Time Payment tab
ws_kpi = wb["On-Time Payment %"]
ws_kpi["B2"] = (
    "Purpose: Shows monthly on-time payment performance and performance "
    "by business segment for invoices due Jan-Jun 2026."
)

write_dataframe(
    ws_kpi, monthly_kpi,
    start_row=4, start_col=2,
    table_name="MonthlyKPI"
)

ws_kpi["B13"] = "Segment-by-month KPI"
write_dataframe(
    ws_kpi, segment_monthly_kpi,
    start_row=14, start_col=2,
    table_name="SegmentMonthlyKPI"
)

# Duplicate-Invoice Exposure tab
ws_dup = wb["Duplicate-Invoice Exposure"]
ws_dup["B2"] = (
    "Purpose: Summarizes duplicate-invoice screening results and highlights "
    "Vehicle candidate records requiring AP review."
)

write_dataframe(
    ws_dup, combined_duplicate_summary,
    start_row=4, start_col=2,
    table_name="DuplicateSummary"
)

ws_dup["B16"] = "Vehicle duplicate candidate details"
write_dataframe(
    ws_dup, vehicle_duplicate_candidates,
    start_row=17, start_col=2,
    table_name="VehicleCandidates"
)

# Save workbook
output_path = str(submission_folder / "Case_A_Results.xlsx")

wb.save(output_path)

print("Analysis tabs exported and workbook saved:")
print(output_path)



ws = wb["Submission"]

# Supporting analysis tabs
analysis_tabs = [
    (
        "On-Time Payment %",
        "Monthly and segment-by-month on-time payment performance",
        "Vehicle on-time rate is 44.63%; monthly rate ranges from 40.00% to 50.98% for Vehicle",
        "Invoices paid in full on/before due date / standard invoices due in the month"
    ),
    (
        "Duplicate-Invoice Exposure",
        "Overall duplicate screening and detailed Vehicle candidate review",
        "18 candidate groups identified overall; Vehicle has 4 groups requiring review",
        "Normalized invoice-number screening plus near-match comparison within company and vendor"
    )
]

for row_num, item in zip(range(68, 70), analysis_tabs):
    tab_name, purpose, takeaway, definition = item
    ws[f"C{row_num}"] = tab_name
    ws[f"D{row_num}"] = purpose
    ws[f"E{row_num}"] = takeaway
    ws[f"F{row_num}"] = definition

# Code details - update the filename after we create the script
ws["D76"] = (
    "Python, pandas, openpyxl; Jupyter/Google Colab"
)
ws["D77"] = (
    "code/run_case_a.py (to be created and tested before final submission)"
)

# AI Declaration
ws_ai = wb["AI Declaration"]

ws_ai["D3"] = "ChatGPT (OpenAI)"

ws_ai["D4"] = (
    "Used for step-by-step Python/ pandas analysis guidance, data-quality "
    "checks, payment matching logic, KPI interpretation, duplicate screening, "
    "Excel workbook preparation, and recommendation drafting."
)

ws_ai["D5"] = (
    "1. Help me calculate on-time payment % by segment and month using the "
    "invoice due-date month and full payment by due date.\n"
    "2. Help me identify potential duplicate invoices, including small "
    "invoice-number variations, and distinguish candidates from confirmed losses.\n"
    "3. Help me prepare the Case A results workbook and an AP Leader recommendation."
)

ws_ai["D6"] = (
    "Checked row counts and reconciliations, reviewed exception records, "
    "spot-checked invoice/payment matches, compared KPI totals with source "
    "counts, and reviewed duplicate candidate details. Raw files were preserved."
)

ws_ai["D7"] = (
    "Saved time on coding and workbook structuring while learning how to "
    "validate joins, payment aggregation, FX conversion, and duplicate screening."
)

ws_ai["D8"] = (
    "Step-by-step guidance helped identify errors, inspect actual dataframe "
    "columns, and keep exceptions visible rather than silently dropping records."
)

ws_ai["D9"] = (
    "Some suggested dataframe names did not match the notebook, causing "
    "NameErrors. I checked the available variables and corrected the names "
    "before exporting."
)

ws_ai["D10"] = (
    "I corrected the interpretation of duplicate screening: candidate invoice "
    "records and preliminary excess estimates are not confirmed duplicate "
    "payments or confirmed financial losses."
)

ws_ai["D11"] = "Yes"

# Wrap long declaration text
from openpyxl.styles import Alignment

for row_num in range(3, 12):
    ws_ai[f"D{row_num}"].alignment = Alignment(
        wrap_text=True,
        vertical="top"
    )

wb.save(output_path)

print("Submission and AI Declaration completed.")
print("Saved:", output_path)


print(segment_monthly_kpi.columns.tolist())
print(segment_monthly_kpi.head())

from openpyxl import load_workbook
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.styles import Font

output_path = str(submission_folder / "Case_A_Results.xlsx")

wb = load_workbook(output_path)

if "KPI Charts" in wb.sheetnames:
    del wb["KPI Charts"]

ws = wb.create_sheet("KPI Charts")

ws["B2"] = "AP Payment Performance — KPI Charts"
ws["B2"].font = Font(bold=True, size=14)

# 1. Overall monthly on-time payment %
ws["B4"] = "Overall Monthly On-Time Payment %"
ws["B5"] = "Due Month"
ws["C5"] = "On-Time %"

for i, row in enumerate(
    monthly_kpi[["due_month", "on_time_payment_pct"]]
    .itertuples(index=False),
    start=6
):
    ws.cell(i, 2, str(row.due_month))
    ws.cell(i, 3, float(row.on_time_payment_pct))

chart1 = LineChart()
chart1.title = "Overall Monthly On-Time Payment"
chart1.y_axis.title = "On-Time Payment (%)"
chart1.x_axis.title = "Due Month"
chart1.add_data(
    Reference(ws, min_col=3, min_row=5, max_row=11),
    titles_from_data=True
)
chart1.set_categories(
    Reference(ws, min_col=2, min_row=6, max_row=11)
)
chart1.height = 7
chart1.width = 14
ws.add_chart(chart1, "E4")

# 2. Vehicle monthly on-time payment %
vehicle_data = segment_monthly_kpi[
    segment_monthly_kpi["segment_report"] == "Vehicle"
].sort_values("due_month")

ws["B14"] = "Vehicle Monthly On-Time Payment %"
ws["B15"] = "Due Month"
ws["C15"] = "On-Time %"

for i, row in enumerate(
    vehicle_data[["due_month", "on_time_payment_pct"]]
    .itertuples(index=False),
    start=16
):
    ws.cell(i, 2, str(row.due_month))
    ws.cell(i, 3, float(row.on_time_payment_pct))

chart2 = LineChart()
chart2.title = "Vehicle Monthly On-Time Payment"
chart2.y_axis.title = "On-Time Payment (%)"
chart2.x_axis.title = "Due Month"
chart2.add_data(
    Reference(ws, min_col=3, min_row=15, max_row=21),
    titles_from_data=True
)
chart2.set_categories(
    Reference(ws, min_col=2, min_row=16, max_row=21)
)
chart2.height = 7
chart2.width = 14
ws.add_chart(chart2, "E14")

# 3. On-time payment % by segment
segment_summary = (
    segment_monthly_kpi
    .groupby("segment_report", as_index=False)
    .agg(
        invoices_due=("invoices_due", "sum"),
        paid_on_time=("paid_on_time", "sum")
    )
)

segment_summary["on_time_pct"] = (
    segment_summary["paid_on_time"]
    / segment_summary["invoices_due"] * 100
)

ws["B24"] = "On-Time Payment % by Segment"
ws["B25"] = "Segment"
ws["C25"] = "On-Time %"

for i, row in enumerate(
    segment_summary[["segment_report", "on_time_pct"]]
    .itertuples(index=False),
    start=26
):
    ws.cell(i, 2, str(row.segment_report))
    ws.cell(i, 3, float(row.on_time_pct))

chart3 = BarChart()
chart3.type = "bar"
chart3.title = "On-Time Payment by Segment"
chart3.x_axis.title = "On-Time Payment (%)"
chart3.y_axis.title = "Segment"
chart3.add_data(
    Reference(
        ws, min_col=3, min_row=25,
        max_row=25 + len(segment_summary)
    ),
    titles_from_data=True
)
chart3.set_categories(
    Reference(
        ws, min_col=2, min_row=26,
        max_row=25 + len(segment_summary)
    )
)
chart3.height = 8
chart3.width = 14
ws.add_chart(chart3, "E24")

wb.save(output_path)

print("KPI charts added and workbook saved:", output_path)

print(vehicle_duplicate_candidates.columns.tolist())
print(vehicle_duplicate_candidates.head(3).to_string())

from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font

output_path = str(submission_folder / "Case_A_Results.xlsx")

wb = load_workbook(output_path)

if "Duplicate Charts" in wb.sheetnames:
    del wb["Duplicate Charts"]

ws = wb.create_sheet("Duplicate Charts")

ws["B2"] = "Vehicle — Duplicate Invoice Review"
ws["B2"].font = Font(bold=True, size=14)

ws["B4"] = "Review Finding"
ws["C4"] = "Value"

ws["B5"] = "Candidate duplicate groups"
ws["C5"] = 4

ws["B6"] = "Groups with complete evidence for estimate"
ws["C6"] = 2

ws["B7"] = "Groups requiring further investigation"
ws["C7"] = 2

ws["B8"] = "Known excess estimate (USD)"
ws["C8"] = 37898.08

# Chart candidate groups and investigation status
chart = BarChart()
chart.type = "bar"
chart.title = "Vehicle Duplicate Review — Group Counts"
chart.x_axis.title = "Number of Groups"
chart.y_axis.title = "Review Status"

chart.add_data(
    Reference(ws, min_col=3, min_row=5, max_row=7),
    titles_from_data=False
)
chart.set_categories(
    Reference(ws, min_col=2, min_row=5, max_row=7)
)
chart.height = 7
chart.width = 14

ws.add_chart(chart, "E4")

ws["B11"] = "Known excess estimate (USD)"
ws["C11"] = 37898.08
ws["B12"] = (
    "Estimate from two complete candidate groups only. "
    "The other two groups remain unresolved; this is not "
    "a confirmed duplicate-payment loss."
)
ws["B12"].alignment = ws["B12"].alignment.copy(wrap_text=True)

wb.save(output_path)

print("Duplicate review chart added and workbook saved:", output_path)

import os
