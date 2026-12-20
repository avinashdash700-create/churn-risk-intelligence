
import pytest

from churn_utils import (
    compute_trend_pct,
    classify_risk,
    analyze_account,
    flag_at_risk,
)


def make_account(weekly_logins):
    return {
        "account_id": "TEST-01",
        "account_name": "Test Account",
        "plan_tier": "Growth",
        "weekly_logins": weekly_logins,
    }


def test_severe_usage_decline():
    logins = [30, 28, 25, 24, 14, 11, 9, 8]

    result = compute_trend_pct(logins)

    assert result == pytest.approx(-60.75, abs=0.01)


def test_stable_usage():
    logins = [20, 22, 21, 23, 20, 22, 21, 23]

    assert compute_trend_pct(logins) == pytest.approx(0.0)


def test_growing_usage():
    logins = [10, 11, 12, 13, 15, 16, 18, 19]

    assert compute_trend_pct(logins) > 0


def test_insufficient_history():
    account = make_account([40, 12, 11, 13, 12])

    result = analyze_account(account)

    assert result["risk_level"] == "Unclassified"
    assert result["trend_pct"] is None
    assert result["is_at_risk"] is False


def test_zero_previous_average():
    logins = [0, 0, 0, 0, 1, 2, 3, 4]

    assert compute_trend_pct(logins) is None


def test_critical_risk_classification():
    assert classify_risk(-50) == "Critical Risk"


def test_high_risk_classification():
    assert classify_risk(-30) == "High Risk"


def test_monitor_classification():
    assert classify_risk(-15) == "Monitor"


def test_healthy_classification():
    assert classify_risk(-10) == "Healthy"


def test_invalid_negative_login_count():
    with pytest.raises(ValueError):
        compute_trend_pct([10, 12, -1, 14, 15, 16, 17, 18])


def test_insufficient_history_cannot_be_flagged():
    account = make_account([9, 11])

    assert flag_at_risk(account) is False


def test_northwind_is_at_risk():
    account = make_account([28, 26, 29, 27, 30, 28, 25, 24, 14, 11, 9, 8])

    assert flag_at_risk(account) is True
