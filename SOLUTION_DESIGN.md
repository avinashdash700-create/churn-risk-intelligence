# Solution Design Document
## Churn Risk Intelligence – Customer Churn Risk Flagging

| Document attribute | Details |
|---|---|
| Assessment | FDE Assessment 2 |
| Application | Churn Risk Intelligence |
| Document version | 1.0 |
| Status | Initial implementation and automated tests completed |
| Primary technology | Python and Streamlit |
| Repository | `churn-risk-intelligence` |
| Working branch | `feature/churn-risk-engine` |

---

## 1. Executive Summary

Churn Risk Intelligence is a customer-usage monitoring application that flags accounts whose weekly login activity has declined significantly. It analyses historical login counts, compares two consecutive four-week periods, assigns an explainable risk category, and presents the results in an interactive Streamlit dashboard.

The current implementation uses deterministic, rule-based calculations. It does not claim to predict the probability that a customer will churn. Instead, it identifies usage patterns that may warrant customer-success attention.

The solution is designed to be lightweight, explainable, testable, and straightforward to extend.

## 2. Business Problem

A sustained reduction in customer engagement can be an early warning sign of possible disengagement. If account teams do not monitor usage consistently, they may miss opportunities to contact customers before renewal or adoption problems become more serious.

The assessment solution addresses this problem by providing a repeatable way to:

- review historical weekly login activity;
- identify material reductions in usage;
- classify accounts using transparent thresholds;
- explain why an account received a classification;
- review customer-level trends; and
- export assessment results for further review.

## 3. Objectives and Scope

### 3.1 Objectives

1. Load the supplied customer usage dataset.
2. validate the structure and values used by the analysis.
3. Calculate usage averages for two consecutive four-week periods.
4. Calculate the percentage change between those periods.
5. Assign a risk category using explicit business thresholds.
6. Display account-level and portfolio-level results.
7. Provide automated tests for normal, boundary, and invalid-input scenarios.

### 3.2 In scope

- Local JSON-based input data.
- Weekly login activity as the engagement indicator.
- Rule-based risk classification.
- Streamlit dashboard and interactive charts.
- Account filtering and search.
- Individual account trend review.
- CSV export.
- Automated tests using Pytest.

### 3.3 Out of scope

- A trained machine-learning churn model.
- Statistically calibrated churn probabilities.
- Live CRM, billing, or support-system integration.
- Automated customer messaging or intervention.
- Production authentication, authorization, and multi-user hosting.
- A production database or scheduled data ingestion pipeline.

## 4. Technology Stack

| Component | Technology | Responsibility |
|---|---|---|
| Programming language | Python 3.13.7 | Application and business logic |
| User interface | Streamlit | Interactive dashboard |
| Data processing | Pandas | Tabular data handling |
| Visualization | Plotly | Charts and usage trends |
| Input data | JSON | Synthetic account and weekly login history |
| Automated testing | Pytest | Unit and edge-case validation |
| IDE | Visual Studio Code | Local development |
| Version control | Git | Change tracking |
| Remote repository | GitHub | Source-code backup and collaboration |

The application uses the local Python environment and does not require a paid AI API or external AI service for its current functionality.

## 5. High-Level Architecture

The application separates data input, business calculations, dashboard presentation, and automated testing.

```text
                 Synthetic customer usage data
                            |
                            v
                   data/account_usage.json
                            |
                            v
                      Data loading
                            |
                            v
                 Validation and preparation
                            |
                            v
                    churn_utils.py
                 Business logic module
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
        Period averages  Trend change   Risk rules
             |              |              |
             +--------------+--------------+
                            |
                            v
                    Account assessments
                            |
                            v
                         app.py
                    Streamlit dashboard
                            |
          +-----------------+------------------+
          |                 |                  |
          v                 v                  v
       KPI summary     Risk charts       Account overview
          |                 |                  |
          +-----------------+------------------+
                            |
                            v
                 Individual account analysis
                            |
                            v
                       CSV export

       tests/test_churn_utils.py
       tests/test_churn_edgecases.py
                |
                v
       Automated business-logic validation
```

### 5.1 Data layer

The data layer reads the supplied JSON file containing customer account details and weekly login counts. The current assessment uses a local file rather than a remote database.

### 5.2 Business logic layer

`churn_utils.py` contains the reusable calculation and classification logic. Keeping these calculations outside the Streamlit presentation code makes them easier to test and maintain.

### 5.3 Presentation layer

`app.py` builds the Streamlit dashboard, presents aggregate and account-level information, and provides interactive controls and export functionality.

### 5.4 Testing layer

The `tests` directory contains automated tests for calculation behaviour, classification boundaries, data validation, and edge cases.

## 6. Input Data

The supplied dataset is stored at:

`data/account_usage.json`

It contains eight synthetic customer accounts with different lengths of weekly login history.

| Account | History available |
|---|---:|
| Northwind Traders | 12 weeks |
| Bluepeak Corp | 12 weeks |
| Solace Digital | 12 weeks |
| Harborview Inc | 12 weeks |
| Cascade Meridian | 12 weeks |
| Fresh Startup Co | 5 weeks |
| Choppy Retail Co | 12 weeks |
| New Signup LLC | 2 weeks |

The analysis uses account identifiers, account names, plan information, and weekly login counts. Accounts with insufficient history are not assigned a usage-trend classification.

## 7. Risk Calculation Methodology

### 7.1 Comparison window

The current rule compares two consecutive four-week periods:

- **Previous period:** the four weeks immediately before the latest four weeks.
- **Recent period:** the latest four weeks.

At least eight weeks of history are therefore required for a complete comparison.

### 7.2 Period averages

Previous four-week average:

`Previous Average = Sum of previous four weekly login counts / 4`

Recent four-week average:

`Recent Average = Sum of latest four weekly login counts / 4`

### 7.3 Percentage change

`Usage Change (%) = ((Recent Average - Previous Average) / Previous Average) × 100`

A negative result indicates a decline. A positive result indicates an increase.

If the previous-period average is zero, the percentage change is undefined because division by zero is not valid. The account is treated as Unclassified rather than being assigned an artificial percentage.

### 7.4 Risk thresholds

The initial assessment rules are:

| Usage change | Classification |
|---|---|
| Less than or equal to -50% | Critical Risk |
| Greater than -50% and less than or equal to -30% | High Risk |
| Greater than -30% and less than or equal to -15% | Monitor |
| Greater than -15% | Healthy |
| Insufficient history or undefined comparison | Unclassified |

These are configurable business rules for the assessment. They are not statistically validated churn-probability thresholds.

### 7.5 Risk flags

The implementation also exposes account attention flags through the business-logic module. The current test suite verifies that a critical-risk account is flagged and that a healthy account or an account with an undefined zero-baseline comparison is not incorrectly flagged.

## 8. Dashboard Functionality

### 8.1 Executive summary

The dashboard displays the total number of accounts and counts by risk category, providing a quick view of the customer portfolio.

### 8.2 Risk distribution

The dashboard includes a donut chart and a bar chart to show the distribution of accounts across risk categories.

### 8.3 Customer account overview

The account overview presents fields such as account ID, customer name, plan, history length, previous and recent usage averages, percentage change, and risk classification. Users can filter by risk category and search for a customer.

### 8.4 Individual customer analysis

Users can select an account to review its risk classification, period averages, explanation of the usage trend, and weekly login trend chart.

### 8.5 Recommended actions

The dashboard displays rule-based customer-success guidance associated with the account's classification. These recommendations are informational; the current application does not send messages or execute interventions.

### 8.6 CSV export

The dashboard provides an option to download the account risk assessment as a CSV file for offline review.

## 9. Validation and Error Handling

The business logic and tests address invalid or unusual data conditions, including:

- missing required account fields;
- missing dataset files;
- malformed JSON;
- invalid dataset structures;
- missing or insufficient weekly login history;
- negative login counts;
- non-numeric login values;
- Boolean values supplied where numeric values are expected;
- `NaN` and positive or negative infinity;
- zero previous-period average; and
- invalid comparison-window values.

An undefined trend is represented as Unclassified. Invalid values are rejected rather than silently converted into misleading risk results.

## 10. Testing Strategy and Results

Pytest is used to validate the business logic independently of the dashboard.

### 10.1 Test suites

| Test file | Focus |
|---|---|
| `tests/test_churn_utils.py` | Core calculation, classification, and risk-flag behaviour |
| `tests/test_churn_edgecases.py` | Boundary conditions, invalid values, and dataset integrity |

### 10.2 Scenarios covered

- Severe usage decline.
- Stable usage.
- Growing usage.
- Insufficient history.
- Zero previous-period average.
- Critical, High Risk, Monitor, and Healthy classifications.
- Invalid negative login counts.
- Invalid numeric and Boolean inputs.
- Non-finite values such as `NaN` and infinity.
- Missing dataset file.
- Malformed JSON.
- Invalid dataset structure.
- Invalid comparison-window values.
- Risk-flag behaviour for healthy, critical, and undefined-baseline accounts.

### 10.3 Verified execution result

The expanded test suite was executed locally using:

```powershell
python -m pytest -v
```

**Verified result: 57 passed, 0 failed.**

This result applies to the test suite at the time of the recorded run. Tests should be rerun after subsequent code changes.

## 11. Security and Reliability Considerations

The current application is a local assessment prototype. The following practices are applied or recommended:

- Keep credentials and secrets out of source code.
- Exclude the virtual environment and local-only files from Git.
- Validate input values before performing calculations.
- Reject invalid numeric values rather than silently accepting them.
- Keep business calculations separate from UI code.
- Use automated tests to detect regressions.
- Use Git commits to preserve implementation history.

Production deployment would require additional security controls, monitoring, access management, and operational review.

## 12. Known Limitations

1. The supplied dataset contains only eight synthetic accounts.
2. Weekly login count is the primary engagement indicator.
3. The current comparison uses fixed four-week windows.
4. The risk thresholds are initial business assumptions, not thresholds calibrated against labelled churn outcomes.
5. The application flags usage-based risk; it does not predict actual churn probability.
6. The current solution does not integrate CRM, billing, support, or product-event data.
7. Customer-success recommendations are rule-based and informational.
8. Data is loaded from a local JSON file.
9. The application is not currently designed as a multi-user production service.

## 13. Future Enhancements

Potential improvements, subject to assessment scope and available time, include:

- configurable comparison windows and risk thresholds;
- ingestion from a CRM or customer analytics platform;
- additional engagement signals beyond login counts;
- historical risk snapshots and trend monitoring;
- persistence in a database;
- role-based access control;
- scheduled data refresh;
- more detailed account prioritization; and
- a predictive model, if sufficient labelled historical churn data becomes available and its performance can be validated.

These are future possibilities and are not represented as implemented features.

## 14. Local Setup and Execution

### Prerequisites

- Windows 11 or another supported operating system.
- Python 3.13 or compatible version.
- Git.

### Clone the repository

```powershell
git clone https://github.com/avinashdash700-create/churn-risk-intelligence.git
cd churn-risk-intelligence
```

### Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Run automated tests

```powershell
python -m pytest -v
```

### Launch the dashboard

```powershell
streamlit run app.py
```

Open `http://localhost:8501` in a browser.

## 15. Project Structure

```text
churn-risk-intelligence/
|
|-- data/
|   `-- account_usage.json
|
|-- tests/
|   |-- test_churn_utils.py
|   `-- test_churn_edgecases.py
|
|-- app.py
|-- churn_utils.py
|-- requirements.txt
|-- SOLUTION_DESIGN.md
|-- README.md
`-- .gitignore
```

The `.venv` directory is created locally and should not be committed to Git.

## 16. Conclusion

Churn Risk Intelligence demonstrates a modular and explainable approach to identifying customer accounts with declining usage. It combines historical usage analysis, transparent rule-based classification, automated tests, and an interactive dashboard.

The current implementation provides a functional assessment prototype and a foundation for future enhancements. Its limitations are documented, particularly the distinction between usage-based risk flagging and a statistically validated churn prediction model.

---

**Document End**

*Churn Risk Intelligence | FDE Assessment 2*
