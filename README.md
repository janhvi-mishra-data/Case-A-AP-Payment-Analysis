# Case A – AP Payment Analysis

**Author:** Janhvi Rajesh Mishra  
**Case:** A – Accounts Payable Payment Analysis  
**Date:** December 1, 2026

---

## Project Overview

This project analyzes Accounts Payable (AP) payment data to evaluate whether the Vehicle segment should be moved to a centralized payment run.

The analysis covers invoice and payment records from SAP and Oracle across multiple entities and business segments, focusing on payment performance, data quality, payment exceptions, and potential duplicate invoices.

## Objectives

- Analyze monthly and segment-level on-time payment performance.
- Identify data-quality issues in invoice, payment, and FX records.
- Aggregate partial payments and assess payment status.
- Identify unmatched payments and reconciliation exceptions.
- Screen for exact and near-duplicate invoices.
- Estimate potential duplicate-invoice exposure.
- Develop a repeatable Python ETL and analysis pipeline.

## Key Findings

| Metric | Finding |
|---|---:|
| Vehicle standard invoices due | 363 |
| Vehicle on-time payment rate | 44.63% |
| Vehicle invoices with missing amounts | 116 |
| Overall duplicate candidate groups | 18 |
| Vehicle duplicate candidate groups | 4 |
| Known USD value of two complete Vehicle candidate groups | $37,898.08 |

## Recommendation

**Do not move the Vehicle segment directly to the central payment run yet.**

The Vehicle segment has a relatively low on-time payment rate, significant missing invoice amounts, and duplicate-invoice candidates requiring investigation.

### Recommended Next Steps

1. Review and validate duplicate-invoice candidates.
2. Resolve missing invoice amounts and supporting records.
3. Investigate unmatched payments and currency/date exceptions.
4. Validate supplier, company, and due-date master data.
5. Conduct a controlled pilot after remediation.

The duplicate-screening results represent potential exposure for review, not confirmed duplicate payments or losses.

## Data Quality and Processing

The analysis includes:

- Exact duplicate-row removal from working copies while preserving raw files.
- Invoice and payment matching using normalized keys.
- FX conversion using valid currency-month rates.
- Identification of missing amounts, dates, currencies, and FX rates.
- Retention of unmatched and unreliable payment records for exception review.
- Reconciliation of source, cleaned, matched, and excluded record counts.

## Tools and Technologies

- Python
- pandas
- openpyxl
- Jupyter Notebook
- Microsoft Excel
- Google Colab

## Project Structure

```text
Case-A-AP-Payment-Analysis/
└── submission_JanhviMishra_case_a/
    ├── input_data/
    │   ├── ap_invoices_sap.csv
    │   ├── ap_invoices_oracle.csv
    │   ├── ap_payments.csv
    │   ├── vendor_master.csv
    │   ├── company_codes.csv
    │   └── fx_rates.csv
    ├── code/
    │   ├── run_case_a.py
    │   ├── Case_A_Analysis.ipynb
    │   └── README.txt
    ├── Case_A_Results.xlsx
    └── duplicate_analysis.xlsx
```

## How to Run

Clone the repository:

```bash
git clone https://github.com/janhvi-mishra-data/Case-A-AP-Payment-Analysis.git
```

Navigate to the submission folder:

```bash
cd Case-A-AP-Payment-Analysis/submission_JanhviMishra_case_a
```

Install the required Python libraries:

```bash
python -m pip install pandas openpyxl ipython
```

Run the analysis:

```bash
python code/run_case_a.py
```

The script reads the input files, performs the analysis, and generates the output workbooks.

## Outputs

- **Case_A_Results.xlsx** – Submission, KPI analysis, charts, and AI declaration.
- **duplicate_analysis.xlsx** – Duplicate-invoice screening and supporting analysis.

## Notes

- Original raw input files are preserved.
- Data-quality exceptions are retained and documented.
- Missing or conflicting FX rates are not guessed.
- Duplicate candidates require validation before any payment or loss conclusion is made.
