# OpsCheck — Operations Data Quality & Reporting Dashboard

OpsCheck is a Python + Streamlit project that checks incoming order data before it is used in business reports. It accepts a CSV file, validates each record, separates accepted rows from rows that need review, displays business metrics, and lets users download reports.

> **Demo project:** This repository uses generated sample data only. It is not connected to SquadStack or any real company's systems. The dataset contains no names, phone numbers, email addresses, or other contact information.

## Why I built it

The project demonstrates practical skills relevant to entry-level operations and QA work:

- Importing and checking CSV data.
- Identifying missing fields, duplicate IDs, invalid values, and incorrect calculations.
- Reviewing data issues before considering a task complete.
- Calculating business metrics from accepted records only.
- Creating clear reports that can be shared with a team.

## Features

- Upload a CSV file or use the included sample dataset.
- Check required columns and validate each row.
- Detect missing values and duplicate order IDs.
- Check numeric values, dates, payment statuses, and delivery statuses.
- Recalculate order totals and flag mismatches.
- Show accepted/flagged record counts and a data-quality rate.
- Display paid revenue, paid orders, pending orders, and average paid order value.
- Visualise revenue by region, payment status, and common data issues.
- Download accepted records and flagged records as separate CSV files.

## Dashboard preview

When you run the app, it opens an interactive dashboard in your browser. Upload a CSV from the sidebar or use the sample file that loads automatically.

## Tech stack

- **Python** — application logic.
- **Pandas** — reading, validating, filtering, and summarising tabular data.
- **Streamlit** — interactive web dashboard.
- **Plotly** — charts.
- **unittest** — automated tests for the validation logic.

## Run locally

### 1. Install Python

Use Python 3.10 or newer. Check your installation:

```bash
python --version
```

### 2. Clone the repository

Replace `YOUR_GITHUB_USERNAME` with your GitHub username after publishing this repository:

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/opscheck-operations-dashboard.git
cd opscheck-operations-dashboard
```

Or download the ZIP from GitHub and extract it.

### 3. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Start the dashboard

```bash
python -m streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`, and open the dashboard in your browser.

## Run the tests

Run the automated tests from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover valid records, incorrect totals, duplicate order IDs, KPI calculations, and missing required columns.

## Sample data format

The included file is `data/sample_orders.csv`. An uploaded CSV must contain these exact column names:

| Column | Meaning | Example |
|---|---|---|
| `order_id` | Unique order identifier | `ORD-0001` |
| `order_date` | Date of the order | `2026-12-01` |
| `region` | Sales region | `North` |
| `category` | Product category | `Books` |
| `quantity` | Number of units | `2` |
| `unit_price` | Price per unit | `100` |
| `discount_pct` | Discount percentage, from 0 to 100 | `10` |
| `total_amount` | Final amount after discount | `180` |
| `payment_status` | `Paid`, `Pending`, `Failed`, or `Refunded` | `Paid` |
| `delivery_status` | `Delivered`, `In Transit`, `Cancelled`, or `Processing` | `Delivered` |

The app checks the expected total using:

```text
quantity × unit_price × (1 − discount_pct / 100)
```

A difference greater than ₹0.01 is flagged as a total mismatch. The sample data intentionally includes a few mistakes so the validation features can be demonstrated.

## Project structure

```text
opscheck-operations-dashboard/
├── .github/
│   └── workflows/
│       └── tests.yml          # Runs unit tests on pushes and pull requests
├── data/
│   └── sample_orders.csv      # Synthetic sample data with deliberate issues
├── reports/
│   └── sample_run_summary.txt # Example validation summary
├── tests/
│   └── test_core.py           # Automated tests
├── .gitattributes
├── .gitignore
├── app.py                     # Streamlit dashboard
├── core.py                    # Data validation and KPI functions
├── generate_sample_data.py    # Recreates the sample dataset
├── GITHUB_SETUP.md            # Steps to publish this project on GitHub
├── LICENSE                    # MIT License
├── README.md
└── requirements.txt           # Python dependencies
```

## How to explain it in an interview

“I built OpsCheck, a Python-based data quality and reporting dashboard. It reads order records from a CSV file and checks for missing fields, duplicate IDs, invalid quantities and discounts, incorrect statuses, invalid dates, and mismatched totals. It separates accepted records from records that need review. It then calculates business metrics using only accepted records and exports both the accepted data and an issue report. I used Pandas for data processing, Streamlit for the dashboard, and Plotly for charts.”

## Possible future improvements

- Store import history in PostgreSQL.
- Add filters by date, region, and category.
- Allow users to download a record-level validation log.
- Add user authentication and role-based access.
- Track corrections between successive imports.

## Author

**Arman Jangra**

This is an educational portfolio project. Only describe features you have personally run, tested, and can explain.
