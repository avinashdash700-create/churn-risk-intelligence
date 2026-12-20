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
# COMPACT DASHBOARD STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
        /* Reduce unused space around the main dashboard. */
        .block-container {
            padding-top: 1.35rem;
            padding-bottom: 1rem;
            max-width: 1600px;
        }

        /* Tighten vertical spacing between Streamlit elements. */
        [data-testid="stVerticalBlock"] {
            gap: 0.65rem;
        }

        /* Make the page title more compact. */
        h1 {
            font-size: 1.85rem !important;
            padding-bottom: 0 !important;
            margin-bottom: 0 !important;
        }

        h2, h3 {
            margin-top: 0.35rem !important;
            margin-bottom: 0.35rem !important;
        }

        /* Compact metric cards while retaining visual separation. */
        [data-testid="stMetric"] {
            background: rgba(128, 128, 128, 0.07);
            border: 1px solid rgba(128, 128, 128, 0.18);
            border-radius: 9px;
            padding: 0.65rem 0.8rem;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.78rem;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.55rem;
        }

        /* Reduce divider whitespace. */
        hr {
            margin: 0.55rem 0 !important;
        }

        /* Keep explanatory messages visually compact. */
        [data-testid="stAlert"] {
            padding: 0.55rem 0.8rem;
        }

        /* Reduce excess space around data tables. */
        [data-testid="stDataFrame"] {
            margin-top: -0.15rem;
        }

        /* Keep captions readable but unobtrusive. */
        [data-testid="stCaptionContainer"] {
            font-size: 0.78rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)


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

st.divider()

kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(
    5,
    gap="small"
)

kpi_col1.metric("Total Accounts", total_accounts)
kpi_col2.metric("Critical Risk", critical_count)
kpi_col3.metric("High Risk", high_count)
kpi_col4.metric("Monitor", monitor_count)
kpi_col5.metric("Healthy", healthy_count)

st.caption(
    f"{needs_attention} accounts require attention | "
    f"{unclassified_count} accounts have insufficient history"
)


# --------------------------------------------------
# RISK DISTRIBUTION
# --------------------------------------------------

st.divider()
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

risk_colors = {
    "Critical Risk": "#DC2626",
    "High Risk": "#F97316",
    "Monitor": "#EAB308",
    "Healthy": "#16A34A",
    "Unclassified": "#64748B"
}

chart_col1, chart_col2 = st.columns(
    2,
    gap="medium"
)

with chart_col1:
    fig_pie = px.pie(
        risk_counts,
        names="Risk Level",
        values="Accounts",
        hole=0.52,
        title="Account Risk Breakdown",
        color="Risk Level",
        color_discrete_map=risk_colors
    )

    fig_pie.update_traces(
        textposition="inside",
        textinfo="percent",
        hole=0.52
    )

    fig_pie.update_layout(
        height=285,
        margin=dict(l=12, r=12, t=48, b=12),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.04,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        title=dict(
            x=0.02,
            xanchor="left",
            font=dict(size=14)
        )
    )

    st.plotly_chart(
        fig_pie,
        width="stretch",
        config={"displayModeBar": False}
    )


with chart_col2:
    fig_bar = px.bar(
        risk_counts,
        x="Risk Level",
        y="Accounts",
        title="Accounts by Risk Category",
        color="Risk Level",
        color_discrete_map=risk_colors,
        text="Accounts"
    )

    fig_bar.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig_bar.update_layout(
        height=285,
        margin=dict(l=25, r=12, t=48, b=42),
        showlegend=False,
        title=dict(
            x=0.02,
            xanchor="left",
            font=dict(size=14)
        ),
        xaxis_title=None,
        yaxis_title="Accounts",
        xaxis=dict(
            tickfont=dict(size=10)
        ),
        yaxis=dict(
            tickfont=dict(size=10),
            rangemode="tozero"
        )
    )

    st.plotly_chart(
        fig_bar,
        width="stretch",
        config={"displayModeBar": False}
    )


# --------------------------------------------------
# CUSTOMER ACCOUNT OVERVIEW
# --------------------------------------------------

st.divider()
st.subheader("Customer Account Overview")

filter_col1, filter_col2 = st.columns(
    [1, 1],
    gap="medium"
)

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
    height=min(350, 48 + (len(filtered_df) * 35)),
    column_config={
        "account_id": "Account ID",
        "account_name": "Customer",
        "plan_tier": "Plan",
        "history_weeks": "History (Weeks)",
        "previous_avg": st.column_config.NumberColumn(
            "Previous Avg.",
            format="%.2f"
        ),
        "recent_avg": st.column_config.NumberColumn(
            "Recent Avg.",
            format="%.2f"
        ),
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

detail_col1, detail_col2, detail_col3 = st.columns(
    3,
    gap="small"
)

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

fig_trend.update_traces(
    line=dict(width=2),
    marker=dict(size=6)
)

fig_trend.update_layout(
    height=285,
    margin=dict(l=25, r=15, t=48, b=35),
    xaxis_title="Historical Week",
    yaxis_title="Number of Logins",
    hovermode="x unified",
    title=dict(
        x=0.02,
        xanchor="left",
        font=dict(size=14)
    ),
    xaxis=dict(
        tickfont=dict(size=10)
    ),
    yaxis=dict(
        tickfont=dict(size=10)
    )
)

st.plotly_chart(
    fig_trend,
    width="stretch",
    config={"displayModeBar": False}
)


# --------------------------------------------------
# RECOMMENDED ACTIONS AND EXPORT
# --------------------------------------------------

st.divider()

action_col, export_col = st.columns(
    [2, 1],
    gap="medium"
)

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

with action_col:
    st.subheader("Recommended Customer Actions")
    st.write(
        recommendations[analysis["risk_level"]]
    )

with export_col:
    st.subheader("Export Account Risk Report")
    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Risk Assessment CSV",
        data=csv_data,
        file_name="churn_risk_assessment.csv",
        mime="text/csv",
        width="stretch"
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.caption(
    "Churn Risk Intelligence | FDE Assessment 2"
)
