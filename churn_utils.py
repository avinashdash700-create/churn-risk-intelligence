
"""
Churn Risk Intelligence
FDE Assessment 2 - Vantage Retail Systems

Business rules:
- Compare the latest 4 weeks against the previous 4 weeks.
- Require at least 8 weeks of history.
- Classify accounts using percentage usage decline.
"""

import json
import math
from pathlib import Path
from numbers import Real


DEFAULT_WINDOW = 4
MINIMUM_HISTORY = DEFAULT_WINDOW * 2

CRITICAL_THRESHOLD = -50.0
HIGH_RISK_THRESHOLD = -30.0
MONITOR_THRESHOLD = -15.0


def load_accounts(path):
    """Load and validate the account dataset structure."""
    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    with file_path.open(encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or not isinstance(data.get("accounts"), list):
        raise ValueError("Dataset must contain an 'accounts' list.")

    return data["accounts"]


def _validate_weekly_logins(weekly_logins):
    """Validate weekly login counts and return normalized values."""
    if not isinstance(weekly_logins, list):
        raise ValueError("weekly_logins must be a list.")

    validated = []

    for value in weekly_logins:
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError("Login counts must be numeric.")

        if not math.isfinite(value) or value < 0:
            raise ValueError("Login counts must be finite and non-negative.")

        validated.append(float(value))

    return validated


def _calculate_period_averages(weekly_logins, window=DEFAULT_WINDOW):
    """Calculate previous and recent period averages."""
    if not isinstance(window, int) or isinstance(window, bool) or window <= 0:
        raise ValueError("window must be a positive integer.")

    values = _validate_weekly_logins(weekly_logins)

    if len(values) < window * 2:
        raise ValueError(
            f"At least {window * 2} weeks of history are required."
        )

    previous = values[-(window * 2):-window]
    recent = values[-window:]

    previous_avg = sum(previous) / window
    recent_avg = sum(recent) / window

    return previous_avg, recent_avg


def compute_trend_pct(weekly_logins, window=DEFAULT_WINDOW):
    """
    Compare recent and previous average logins.

    Returns:
        Percentage change (negative means declining usage).
        None when the previous-period average is zero.
    """
    previous_avg, recent_avg = _calculate_period_averages(
        weekly_logins, window
    )

    if previous_avg == 0:
        return None

    return ((recent_avg - previous_avg) / previous_avg) * 100



def classify_risk(trend_pct):
    """Classify an account based on its percentage usage change."""

    # None represents an undefined percentage change.
    if trend_pct is None:
        return "Unclassified"

    # Reject Boolean and non-numeric values.
    if isinstance(trend_pct, bool) or not isinstance(trend_pct, Real):
        raise ValueError(
            "trend_pct must be a finite number or None."
        )

    # Reject NaN and infinity.
    if not math.isfinite(trend_pct):
        raise ValueError(
            "trend_pct must be a finite number or None."
        )

    if trend_pct <= CRITICAL_THRESHOLD:
        return "Critical Risk"

    if trend_pct <= HIGH_RISK_THRESHOLD:
        return "High Risk"

    if trend_pct <= MONITOR_THRESHOLD:
        return "Monitor"

    return "Healthy"



def analyze_account(account, window=DEFAULT_WINDOW):
    """
    Analyse one account and return an explainable risk assessment.
    """
    required_fields = ("account_id", "account_name", "weekly_logins")

    for field in required_fields:
        if field not in account:
            raise ValueError(f"Missing required account field: {field}")

    weekly_logins = _validate_weekly_logins(account["weekly_logins"])
    history_weeks = len(weekly_logins)

    result = {
        "account_id": account["account_id"],
        "account_name": account["account_name"],
        "plan_tier": account.get("plan_tier", "Unknown"),
        "history_weeks": history_weeks,
        "previous_avg": None,
        "recent_avg": None,
        "trend_pct": None,
        "risk_level": "Unclassified",
        "is_at_risk": False,
        "needs_attention": False,
        "reason": ""
    }

    if history_weeks < window * 2:
        result["reason"] = (
            f"Only {history_weeks} weeks of history available. "
            f"At least {window * 2} weeks are required."
        )
        return result

    previous_avg, recent_avg = _calculate_period_averages(
        weekly_logins, window
    )

    result["previous_avg"] = round(previous_avg, 2)
    result["recent_avg"] = round(recent_avg, 2)

    trend_pct = compute_trend_pct(weekly_logins, window)

    if trend_pct is None:
        result["reason"] = (
            "Previous-period average is zero. "
            "Percentage change cannot be calculated reliably."
        )
        return result

    risk_level = classify_risk(trend_pct)

    result["trend_pct"] = round(trend_pct, 2)
    result["risk_level"] = risk_level
    result["is_at_risk"] = trend_pct <= HIGH_RISK_THRESHOLD
    result["needs_attention"] = trend_pct <= MONITOR_THRESHOLD

    result["reason"] = (
        f"Average weekly logins changed from {previous_avg:.2f} "
        f"to {recent_avg:.2f}, representing a "
        f"{abs(trend_pct):.1f}% decline."
        if trend_pct < 0
        else
        f"Average weekly logins changed from {previous_avg:.2f} "
        f"to {recent_avg:.2f}, representing a "
        f"{trend_pct:.1f}% increase."
        if trend_pct > 0
        else
        "Average weekly logins remained unchanged."
    )

    return result


def flag_at_risk(account, window=DEFAULT_WINDOW,
                 decline_threshold_pct=HIGH_RISK_THRESHOLD):
    """Return True when an account meets the configured risk threshold."""
    analysis = analyze_account(account, window)

    if analysis["trend_pct"] is None:
        return False

    return analysis["trend_pct"] <= decline_threshold_pct


if __name__ == "__main__":
    dataset_path = Path(__file__).parent / "data" / "account_usage.json"

    accounts = load_accounts(dataset_path)

    print("\nCHURN RISK ASSESSMENT")
    print("=" * 75)

    for account in accounts:
        result = analyze_account(account)

        print(
            f"{result['account_id']} | "
            f"{result['account_name']:<22} | "
            f"{str(result['trend_pct']):>8} | "
            f"{result['risk_level']}"
        )
        print(f"  Reason: {result['reason']}")

    print("=" * 75)
