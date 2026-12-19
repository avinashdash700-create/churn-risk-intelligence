
import streamlit as st
import pandas as pd
import plotly.express as px

from pathlib import Path
from churn_utils import load_accounts, analyze_account


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Churn Risk Intelligence",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "account_usage.json"


# --------------------------------------------------
# LOAD AND ANALYSE DATA
# --------------------------------------------------

@st.cache_data
def get_account_analysis():
    accounts = load_accounts(DATA_PATH)

    results = [
        analyze_account(account)
        for account in accounts
    ]

    return accounts, pd.DataFrame(results)


try:
    accounts, df = get_account_analysis()

except (FileNotFoundError, ValueError, OSError) as error:
    st.error(f"Unable to load assessment data: {error}")
    st.stop()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📊 Churn Risk Intelligence")
st.caption(
    "Customer usage monitoring and early churn-risk detection"
)

st.divider()


# --------------------------------------------------
# KPI METRICS
# --------------------------------------------------

total_accounts = len(df)

critical_count = (
    df["risk_level"] == "Critical Risk"
).sum()

high_count = (
    df["risk_level"] == "High Risk"
).sum()

monitor_count = (
    df["risk_level"] == "Monitor"
).sum()

healthy_count = (
    df["risk_level"] == "Healthy"
).sum()

unclassified_count = (
    df["risk_level"] == "Unclassified"
).sum()

needs_attention = critical_count + high_count + monitor_count


col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Accounts", total_accounts)
col2.metric("Critical Risk", critical_count)
col3.metric("High Risk", high_count)
col4.metric("Monitor", monitor_count)
col5.metric("Healthy", healthy_count)

st.caption(
    f"{needs_attention} accounts require attention | "
    f"{unclassified_count} accounts have insufficient history"
)

st.divider()


# --------------------------------------------------
# RISK DISTRIBUTION
# --------------------------------------------------

st.subheader("Risk Distribution")

risk_order = [
    "Critical Risk",
    "High Risk",
    "Monitor",
    "Healthy",
    "Unclassified"
]

risk_counts = (
    df["risk_level"]
    .value_counts()
    .reindex(risk_order, fill_value=0)
    .reset_index()
)

risk_counts.columns = ["Risk Level", "Accounts"]

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    fig_pie = px.pie(
        risk_counts,
        names="Risk Level",
        values="Accounts",
        hole=0.45,
        title="Account Risk Breakdown",
        color="Risk Level",
        color_discrete_map={
            "Critical Risk": "#DC2626",
            "High Risk": "#F97316",
            "Monitor": "#EAB308",
            "Healthy": "#16A34A",
            "Unclassified": "#64748B"
        }
    )

    st.plotly_chart(fig_pie, width="stretch")


with chart_col2:

    fig_bar = px.bar(
        risk_counts,
        x="Risk Level",
        y="Accounts",
        title="Accounts by Risk Category",
        color="Risk Level",
        color_discrete_map={
            "Critical Risk": "#DC2626",
            "High Risk": "#F97316",
            "Monitor": "#EAB308",
            "Healthy": "#16A34A",
            "Unclassified": "#64748B"
        }
    )

    st.plotly_chart(fig_bar, width="stretch")


st.divider()


# --------------------------------------------------
# CUSTOMER ACCOUNT OVERVIEW
# --------------------------------------------------

st.subheader("Customer Account Overview")

filter_col1, filter_col2 = st.columns(2)

with filter_col1:
    selected_risk = st.multiselect(
        "Filter by Risk Level",
        options=risk_order,
        default=risk_order
    )

with filter_col2:
    search_text = st.text_input(
        "Search Customer",
        placeholder="Enter customer name..."
    )


filtered_df = df[
    df["risk_level"].isin(selected_risk)
].copy()

if search_text:
    filtered_df = filtered_df[
        filtered_df["account_name"].str.contains(
            search_text,
            case=False,
            na=False
        )
    ]


display_columns = [
    "account_id",
    "account_name",
    "plan_tier",
    "history_weeks",
    "previous_avg",
    "recent_avg",
    "trend_pct",
    "risk_level"
]

st.dataframe(
    filtered_df[display_columns],
    width="stretch",
    hide_index=True,
    column_config={
        "account_id": "Account ID",
        "account_name": "Customer",
        "plan_tier": "Plan",
        "history_weeks": "History (Weeks)",
        "previous_avg": "Previous Avg.",
        "recent_avg": "Recent Avg.",
        "trend_pct": st.column_config.NumberColumn(
            "Usage Change (%)",
            format="%.2f%%"
        ),
        "risk_level": "Risk Classification"
    }
)


# --------------------------------------------------
# INDIVIDUAL CUSTOMER ANALYSIS
# --------------------------------------------------

st.divider()

st.subheader("Individual Customer Analysis")

selected_account = st.selectbox(
    "Select Customer Account",
    options=df["account_name"].tolist()
)

account = next(
    item for item in accounts
    if item["account_name"] == selected_account
)

analysis = analyze_account(account)

detail_col1, detail_col2, detail_col3 = st.columns(3)

detail_col1.metric(
    "Risk Classification",
    analysis["risk_level"]
)

detail_col2.metric(
    "Previous 4-Week Average",
    analysis["previous_avg"]
    if analysis["previous_avg"] is not None
    else "N/A"
)

detail_col3.metric(
    "Recent 4-Week Average",
    analysis["recent_avg"]
    if analysis["recent_avg"] is not None
    else "N/A"
)

st.info(analysis["reason"])


# --------------------------------------------------
# WEEKLY LOGIN TREND
# --------------------------------------------------

weekly_data = pd.DataFrame({
    "Week": [
        f"Week {i + 1}"
        for i in range(len(account["weekly_logins"]))
    ],
    "Weekly Logins": account["weekly_logins"]
})

fig_trend = px.line(
    weekly_data,
    x="Week",
    y="Weekly Logins",
    markers=True,
    title=f"Weekly Login Trend – {selected_account}"
)

fig_trend.update_layout(
    xaxis_title="Historical Week",
    yaxis_title="Number of Logins",
    hovermode="x unified"
)

st.plotly_chart(
    fig_trend,
    width="stretch"
)


# --------------------------------------------------
# RECOMMENDED ACTIONS
# --------------------------------------------------

st.divider()

st.subheader("Recommended Customer Actions")

recommendations = {
    "Critical Risk": (
        "Immediate customer-success intervention. "
        "Contact the customer, investigate adoption issues "
        "and arrange an account health review."
    ),
    "High Risk": (
        "Prioritize customer outreach. "
        "Identify declining usage drivers and agree on "
        "an adoption improvement plan."
    ),
    "Monitor": (
        "Monitor usage trends and schedule a proactive "
        "customer check-in."
    ),
    "Healthy": (
        "Continue regular engagement and identify "
        "opportunities for customer expansion."
    ),
    "Unclassified": (
        "Collect additional usage history before "
        "assigning a churn-risk classification."
    )
}

st.write(
    recommendations[analysis["risk_level"]]
)


# --------------------------------------------------
# EXPORT RESULTS
# --------------------------------------------------

st.divider()

st.subheader("Export Account Risk Report")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Risk Assessment CSV",
    data=csv_data,
    file_name="churn_risk_assessment.csv",
    mime="text/csv"
)


st.caption(
    "Churn Risk Intelligence | FDE Assessment 2"
)
