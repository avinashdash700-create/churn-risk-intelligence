# Churn Risk Intelligence

### Customer Usage Monitoring & Early Churn-Risk Flagging

**FDE Assessment 2 | Python | Streamlit | Pandas | Plotly | Pytest**

## 1. Project Overview

Churn Risk Intelligence is a lightweight customer-usage monitoring application designed to identify accounts exhibiting significant declines in weekly login activity.

The application analyses historical customer engagement data, compares usage across consecutive four-week periods, and flags accounts that may require customer-success intervention.

It provides an interactive dashboard for monitoring customer health, investigating individual accounts, and reviewing explainable risk classifications.

> This solution uses deterministic, rule-based risk flagging. It does not calculate statistically validated churn probabilities.

## 2. Business Problem

Customer disengagement can be an early indicator of potential churn.

Without systematic monitoring, customer-success teams may identify declining engagement too late to intervene effectively.

This application addresses the problem by:

- Monitoring weekly customer login activity.
- Identifying significant usage declines.
- Categorizing accounts according to defined risk thresholds.
- Explaining the reasons behind risk classifications.
- Supporting proactive customer-success decisions.

## 3. Key Features

- **Executive Dashboard:** Overall account health and risk KPIs.
- **Risk Distribution:** Interactive donut and bar charts.
- **Customer Overview:** Searchable and filterable account table.
- **Individual Customer Analysis:** Detailed usage trends and risk classification.
- **Risk Explanations:** Understand why an account is flagged.
- **Recommended Actions:** Rule-based customer-success recommendations.
- **CSV Export:** Download customer risk assessment results.
- **Automated Testing:** Unit and edge-case validation using Pytest.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core programming language |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| Plotly | Data visualization |
| JSON | Customer usage dataset |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Source-code repository |

## 5. Risk Calculation Methodology

The application compares two consecutive four-week periods.

**Previous Average:** Average weekly logins over the preceding four weeks.

**Recent Average:** Average weekly logins over the latest four weeks.

**Usage Change Formula:**

`((Recent Average - Previous Average) / Previous Average) × 100`

### Risk Classification

| Usage Change | Classification |
|---|---|
| ≤ -50% | Critical Risk |
| > -50% and ≤ -30% | High Risk |
| > -30% and ≤ -15% | Monitor |
| > -15% | Healthy |
| Insufficient history or undefined comparison | Unclassified |

A minimum of eight weeks of history is required.

If the previous-period average is zero, the percentage change is undefined and the account is classified as Unclassified.

These thresholds are initial business assumptions, not statistically calibrated churn probabilities.

## 6. Application Architecture

The solution separates data loading, business calculations, presentation, and testing.

```text
Customer Usage Dataset (JSON)
           |
           v
      Data Loading
           |
           v
    Data Validation
           |
           v
     churn_utils.py
     Business Logic
           |
           v
   Trend Calculation
           |
           v
   Risk Classification
           |
           v
         app.py
   Streamlit Dashboard
           |
     +-----+------+
     |            |
     v            v
 Risk Charts   Customer Analysis
     |            |
     +-----+------+
           |
           v
       CSV Export
```

## 7. Project Structure

```text
churn-risk-intelligence/
│
├── data/
│   └── account_usage.json
│
├── tests/
│   ├── test_churn_utils.py
│   └── test_churn_edgecases.py
│
├── app.py
├── churn_utils.py
├── requirements.txt
├── SOLUTION_DESIGN.md
├── README.md
└── .gitignore
```

## 8. Getting Started

### Prerequisites

- Python 3.13 or compatible version.
- Git.
- Windows 11 or another supported operating system.

### Step 1: Clone the repository

```powershell
git clone --branch feature/churn-risk-engine --single-branch https://github.com/avinashdash700-create/churn-risk-intelligence.git

cd churn-risk-intelligence
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Execute automated tests

```powershell
python -m pytest -v
```

**Last recorded result: 57 passed, 0 failed.**

### Step 6: Launch the application

```powershell
streamlit run app.py
```

Open the following URL:

`http://localhost:8501`

To stop the application, press `Ctrl + C` in the terminal running Streamlit.

## 9. Testing Strategy

The application includes two automated test suites.

| Test file | Coverage |
|---|---|
| `test_churn_utils.py` | Core calculations, risk classification and risk flags |
| `test_churn_edgecases.py` | Invalid inputs, boundary conditions, data integrity and mathematical edge cases |

### Edge cases covered

- Insufficient historical records.
- Empty login history.
- Negative login counts.
- Missing and non-numeric values.
- Boolean values supplied as numeric inputs.
- NaN and infinity.
- Zero previous-period average.
- Invalid comparison windows.
- Risk classification boundaries.
- Missing dataset files.
- Malformed JSON.
- Invalid dataset structures.

Run the complete suite:

```powershell
python -m pytest -v
```

## 10. Known Limitations

- The supplied dataset contains eight synthetic customer accounts.
- Weekly login frequency is the primary engagement indicator.
- The implementation uses fixed four-week comparison windows.
- Risk thresholds are business assumptions and have not been statistically calibrated.
- The application identifies usage-based risk rather than predicting actual churn probability.
- No CRM, billing, or customer support integration is currently implemented.
- Recommended actions are rule-based and informational.
- The application currently uses a local JSON dataset.
- Production authentication, authorization and multi-user deployment are outside the current scope.

## 11. Future Enhancements

Potential future improvements include:

- Configurable risk thresholds and comparison windows.
- Integration with CRM and customer-success platforms.
- Additional engagement indicators.
- Historical customer risk monitoring.
- Database integration.
- Automated data ingestion.
- Personalized retention recommendations.
- Predictive modelling using sufficient labelled historical churn data.

These enhancements are not part of the current implementation.

## 12. Solution Design

For detailed technical information, refer to:

[`SOLUTION_DESIGN.md`](SOLUTION_DESIGN.md)

This document covers the business problem, assumptions, architecture, risk calculation methodology, testing approach, trade-offs and future considerations.

## 13. Repository

**GitHub Repository:**

https://github.com/avinashdash700-create/churn-risk-intelligence

**Development Branch:**

`feature/churn-risk-engine`

## 14. Dashboard Screenshots

### a. Dashboard Overview

The dashboard provides an executive overview of customer health, including total accounts, risk distribution, and a searchable customer account table.

![Churn Risk Intelligence Dashboard Overview](docs/images/dashboard-overview.png)

### b. Individual Customer Analysis

The individual customer analysis section provides detailed risk classification, historical usage averages, weekly login trends, recommended customer-success actions, and CSV export functionality.

![Individual Customer Analysis](docs/images/customer-analysis.png)

---

*Churn Risk Intelligence | FDE Assessment 2*