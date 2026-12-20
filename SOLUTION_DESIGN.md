# Solution Design — Churn Risk Intelligence

**Assessment:** FDE Assessment 2  
**Customer:** Vantage Retail Systems  
**Application:** Churn Risk Intelligence  
**Technology:** Python 3.13, Streamlit, Pandas, Plotly, Pytest  
**Repository:** `churn-risk-intelligence`  
**Primary branch:** `main`

## 1. Problem and objective

Vantage Retail Systems currently learns that a customer may leave only when the customer communicates a non-renewal decision. The Customer Success team has weekly account login counts but needs a consistent way to spot declining engagement early enough to investigate and intervene.

The solution analyses weekly login history, identifies material changes in recent usage, and presents an explainable account-level risk flag. It is an **early-warning aid**, not a prediction of whether or when an account will churn.

## 2. Assumptions and scope

Because the request did not define “at risk,” I made the following initial assumptions:

- Weekly login count is the available proxy for customer engagement.
- Two consecutive four-week periods provide a simple, understandable comparison.
- At least eight weeks of history are required to calculate a complete comparison.
- Accounts with insufficient history or a zero previous-period average are marked **Unclassified**, rather than assigned a misleading percentage.
- Initial thresholds are business rules for triage and must be reviewed with Customer Success using real outcomes.

Version 1 uses the supplied local JSON dataset of eight synthetic accounts. It includes validation, risk classification, a Streamlit dashboard, account filtering and search, individual trend review, recommended next steps, CSV export, and automated tests.

CRM, billing, support-ticket, product-event, automated messaging, production authentication, and a trained machine-learning model are outside the current scope.

## 3. Proposed approach

The implementation separates the data, business logic, presentation, and test responsibilities:

1. **Data:** Load account metadata and weekly login counts from `data/account_usage.json`; validate required fields and values.
2. **Business logic:** `churn_utils.py` calculates period averages, percentage change, risk classification, explanations, and attention flags.
3. **Presentation:** `app.py` uses Streamlit, Pandas, and Plotly to show portfolio KPIs, risk distribution, account details, weekly trends, and CSV export.
4. **Quality:** Pytest validates calculations, classification boundaries, invalid inputs, data integrity, and edge cases independently of the dashboard.

### Risk calculation

Compare the four weeks immediately before the latest four weeks with the latest four weeks:

- Previous average = previous four weekly login counts ÷ 4
- Recent average = latest four weekly login counts ÷ 4
- Usage change (%) = ((recent average − previous average) ÷ previous average) × 100

The initial classification rules are:

| Usage change | Classification |
|---|---|
| ≤ −50% | Critical Risk |
| > −50% and ≤ −30% | High Risk |
| > −30% and ≤ −15% | Monitor |
| > −15% | Healthy |
| Insufficient history or undefined comparison | Unclassified |

The thresholds are transparent and easy to explain to account teams. They are not calibrated churn probabilities. A critical or high-risk result indicates that an account deserves investigation; it does not establish that churn will occur.

## 4. Design choices and trade-offs

- **Rules rather than machine learning:** A deterministic approach is explainable, quick to implement, and appropriate for a small synthetic dataset without labelled churn outcomes. The trade-off is that thresholds may generate false positives or miss churn signals.
- **Four-week averages rather than a complex time-series model:** This smooths some week-to-week variation and is straightforward for a Customer Success user to understand. It can, however, hide short-lived changes and seasonal patterns.
- **Local JSON rather than a database or live integration:** This keeps the prototype easy to run and within the assessment timebox. It is not suitable for concurrent production use or continuously refreshed customer data.
- **Separate business logic from the UI:** This improves testability and makes the calculations reusable if the presentation layer changes.
- **Unclassified rather than forced classification:** New accounts and zero-baseline cases should not be labelled healthy or at risk when the comparison is not meaningful.

## 5. Validation, limitations, and next steps

The test suite covers normal trends, risk boundaries, insufficient history, zero baselines, negative and non-numeric values, Boolean and non-finite values, malformed or missing data, invalid structures, and invalid comparison settings. The recorded run completed with **57 passed and 0 failed**; tests should be rerun after any subsequent code changes.

Current limitations:

- The dataset contains only eight synthetic accounts.
- Weekly logins are the only engagement signal.
- The comparison window and thresholds are initial assumptions.
- There is no CRM, billing, support, or product-event integration.
- Recommendations are informational; the application does not contact customers.
- Data is loaded from a local file, and the prototype has no production authentication, role-based access, or multi-user operating model.
- The solution flags usage-based risk; it does not predict actual churn probability.

With more time and real data, I would first validate the thresholds with Customer Success and compare historical flags against renewal/churn outcomes. I would then add additional engagement and account-health signals, configurable windows, scheduled ingestion from approved source systems, persistent risk history, access controls, monitoring, and operational ownership. A predictive model would be considered only after sufficient labelled data is available and its performance can be validated against the rule-based baseline.

## 6. Local execution

```powershell
git clone https://github.com/avinashdash700-create/churn-risk-intelligence.git
cd churn-risk-intelligence
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -v
streamlit run app.py
```

Open `http://localhost:8501` in a browser.

---

*Churn Risk Intelligence | FDE Assessment 2*
