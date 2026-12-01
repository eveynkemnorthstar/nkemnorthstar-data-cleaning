# NkemNorthstar Data Cleaning Project

## Project Overview

This project demonstrates how Python can be used to identify and clean common data quality issues in transaction datasets.

Real-world transaction data can contain inconsistent formatting, missing values, duplicate records, invalid dates, and inconsistent category names. These issues can affect reporting, analysis, and business decisions.

This project uses Python to standardize transaction data, address common data quality issues, and generate cleaning reports that help users understand the changes made to the data.

## Project Objectives

- Identify common data quality issues in transaction records.
- Standardize inconsistent text and category values.
- Clean and normalize date and numeric fields.
- Handle missing values and duplicate records.
- Generate cleaned CSV files.
- Produce a data cleaning report summarizing the results.

## Tools and Technologies

- **Python 3** – Data cleaning and transformation.
- **CSV** – Input and output data format.
- **JSON** – Cleaning report output.
- **Git and GitHub** – Version control and project documentation.

The script uses Python's standard library.

## Data Quality Issues Addressed

The cleaning process addresses the following issues:

| Data Quality Issue | Cleaning Approach |
|---|---|
| Inconsistent capitalization | Standardizes text values to lowercase |
| Leading and trailing spaces | Removes unnecessary whitespace |
| Inconsistent status values | Standardizes `fail`, `failed`, and `FAIL` to `failed`; standardizes success variations to `success` |
| Inconsistent card types | Standardizes variations such as `MastCard`, `Master-Card`, and `MasterCard` to `master card` |
| Inconsistent city names | Standardizes known variations such as `THR`, `ThRan`, and `Tehran` to `tehran` |
| Missing values | Identifies common null markers and treats them as missing |
| Inconsistent date formats | Converts recognized date formats into a consistent format |
| Numeric formatting | Standardizes numeric values while preserving the original meaning |
| Duplicate records | Removes exact duplicate rows after normalization |
| Empty and malformed rows | Skips empty rows and handles malformed records |

**Note:** Suspicious numeric values, such as negative or unusually large transaction amounts, are preserved rather than automatically deleted. These values should be reviewed before being changed.

## Project Structure

```text
nkemnorthstar-data-cleaning/
│
├── raw/
│   ├── trx.csv
│   ├── trx-99.csv
│   ├── trx-10k.csv
│   └── trx-extra-10k.csv
│
├── output/
│   ├── trx_cleaned.csv
│   ├── trx-99_cleaned.csv
│   ├── trx-10k_cleaned.csv
│   ├── trx-extra-10k_cleaned.csv
│   └── cleaning_report.json
│
├── clean_data.py
├── README.md
└── .gitignore
```

The `raw/` folder contains the original datasets. The `output/` folder is generated when the cleaning script runs.

## How to Run the Project

### 1. Clone the Repository

```bash
git clone https://github.com/Eveykon/nkemnorthstar-data-cleaning.git
```

### 2. Navigate to the Project Folder

```bash
cd nkemnorthstar-data-cleaning
```

### 3. Create a Virtual Environment (Optional)

```bash
python -m venv .venv
```

Activate it on Windows Git Bash:

```bash
source .venv/Scripts/activate
```

### 4. Run the Cleaning Script

Make sure your CSV files are inside the `raw/` folder.

```bash
python clean_data.py
```

The script processes the CSV files and saves the cleaned datasets and cleaning report in the `output/` folder.

## Cleaning and Standardization Examples

The following examples illustrate the intended standardization rules:

| Original Value | Cleaned Value |
|---|---|
| `FAIL` | `failed` |
| `fail` | `failed` |
| `Failed` | `failed` |
| `Success` | `success` |
| `succeed` | `success` |
| `MastCard` | `master card` |
| `Master-Card` | `master card` |
| `MasterCard` | `master card` |
| `Vsa` | `visa` |
| `THR` | `tehran` |
| `ThRan` | `tehran` |

## Data Validation

After cleaning, the output should be reviewed to confirm that the transformations were applied correctly.

Validation checks include:

- Confirming that cleaned CSV files were generated.
- Checking that status and card type variations were standardized.
- Reviewing missing-value counts.
- Checking that recognized dates use the standardized date format.
- Confirming that exact duplicate rows were removed.
- Reviewing negative and unusually large numeric values.
- Comparing the original and cleaned datasets to understand changes in record counts.

The `cleaning_report.json` file provides a summary of the cleaning process and reported data quality issues.

## Screenshots

Screenshots can be added here to demonstrate the project workflow and results.

### 1. Original Data

Show a sample of the original transaction data before cleaning.

`![Original Data](screenshots/original-data.png)`

### 2. Data Cleaning Script

Show the Python script and its standardization logic.

`![Python Cleaning Script](screenshots/cleaning-script.png)`

### 3. Cleaned Data

Show the cleaned transaction data after running the script.

`![Cleaned Data](screenshots/cleaned-data.png)`

### 4. Cleaning Report

Show the generated JSON report containing cleaning statistics.

`![Cleaning Report](screenshots/cleaning-report.png)`

## Project Outcome

This project demonstrates practical data engineering and data preparation skills, including:

- Python-based data cleaning and transformation.
- Data quality assessment and validation.
- Text and category standardization.
- Date and numeric data handling.
- CSV processing and JSON reporting.
- Building a reusable data cleaning workflow.

## Author

**NkemNorthstar Data Services**

GitHub: [NkemNorthstar Data Cleaning](https://github.com/Eveykon/nkemnorthstar-data-cleaning)

Services: Data Cleaning | Excel Management | Data Validation | Power BI Dashboards