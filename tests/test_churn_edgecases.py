
import json
import math
import pytest

from churn_utils import (
    load_accounts,
    compute_trend_pct,
    classify_risk,
    analyze_account,
    flag_at_risk,
)


def make_account(weekly_logins):
    return {
        "account_id": "EDGE-01",
        "account_name": "Edge Test Account",
        "plan_tier": "Growth",
        "weekly_logins": weekly_logins,
    }


# --------------------------------------------------
# 1. HISTORICAL DATA EDGE CASES
# --------------------------------------------------

def test_empty_login_history():
    result = analyze_account(make_account([]))

    assert result["risk_level"] == "Unclassified"
    assert result["trend_pct"] is None


def test_seven_weeks_history():
    result = analyze_account(make_account([10, 12, 11, 13, 9, 8, 7]))

    assert result["risk_level"] == "Unclassified"
    assert result["history_weeks"] == 7


def test_exactly_eight_weeks_history():
    result = analyze_account(make_account([10, 10, 10, 10, 10, 10, 10, 10]))

    assert result["risk_level"] == "Healthy"
    assert result["trend_pct"] == 0.0


# --------------------------------------------------
# 2. INVALID LOGIN DATA
# --------------------------------------------------

@pytest.mark.parametrize(
    "invalid_value",
    [
        None,
        "10",
        True,
        -5,
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_invalid_login_values(invalid_value):
    logins = [10, 12, 11, 13, 10, 12, 11, 13]
    logins[-1] = invalid_value

    with pytest.raises(ValueError):
        compute_trend_pct(logins)


def test_missing_weekly_logins():
    account = {
        "account_id": "EDGE-02",
        "account_name": "Missing Usage",
        "plan_tier": "Starter",
    }

    with pytest.raises(ValueError, match="weekly_logins"):
        analyze_account(account)


def test_missing_account_id():
    account = {
        "account_name": "Missing ID",
        "plan_tier": "Starter",
        "weekly_logins": [10] * 8,
    }

    with pytest.raises(ValueError, match="account_id"):
        analyze_account(account)


# --------------------------------------------------
# 3. MATHEMATICAL EDGE CASES
# --------------------------------------------------

def test_zero_previous_and_zero_recent_usage():
    logins = [0, 0, 0, 0, 0, 0, 0, 0]

    assert compute_trend_pct(logins) is None


def test_zero_previous_positive_recent_usage():
    logins = [0, 0, 0, 0, 5, 10, 15, 20]

    assert compute_trend_pct(logins) is None


def test_large_usage_increase():
    logins = [1, 1, 1, 1, 100, 100, 100, 100]

    assert compute_trend_pct(logins) == pytest.approx(9900.0)


def test_large_usage_decline():
    logins = [100, 100, 100, 100, 1, 1, 1, 1]

    assert compute_trend_pct(logins) == pytest.approx(-99.0)


@pytest.mark.parametrize(
    "invalid_window",
    [0, -1, True],
)
def test_invalid_comparison_window(invalid_window):
    with pytest.raises(ValueError):
        compute_trend_pct([10] * 8, window=invalid_window)


# --------------------------------------------------
# 4. RISK CLASSIFICATION BOUNDARIES
# --------------------------------------------------

@pytest.mark.parametrize(
    "trend, expected",
    [
        (-14.99, "Healthy"),
        (-15.00, "Monitor"),
        (-15.01, "Monitor"),
        (-29.99, "Monitor"),
        (-30.00, "High Risk"),
        (-30.01, "High Risk"),
        (-49.99, "High Risk"),
        (-50.00, "Critical Risk"),
        (-50.01, "Critical Risk"),
        (0.00, "Healthy"),
        (50.00, "Healthy"),
    ],
)
def test_risk_classification_boundaries(trend, expected):
    assert classify_risk(trend) == expected

@pytest.mark.parametrize(
    "invalid_trend",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
        "invalid",
        True,
    ],
)
def test_invalid_trend_values(invalid_trend):
    with pytest.raises(ValueError):
        classify_risk(invalid_trend)


def test_none_trend_returns_unclassified():
    assert classify_risk(None) == "Unclassified"



# --------------------------------------------------
# 5. RISK FLAG EDGE CASES
# --------------------------------------------------

def test_zero_baseline_account_not_flagged():
    account = make_account([0, 0, 0, 0, 10, 10, 10, 10])

    assert flag_at_risk(account) is False


def test_healthy_account_not_flagged():
    account = make_account([10, 10, 10, 10, 12, 12, 12, 12])

    assert flag_at_risk(account) is False


def test_critical_account_flagged():
    account = make_account([100, 100, 100, 100, 10, 10, 10, 10])

    assert flag_at_risk(account) is True


# --------------------------------------------------
# 6. DATASET INTEGRITY
# --------------------------------------------------

def test_missing_dataset_file(tmp_path):
    missing_file = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError):
        load_accounts(missing_file)


def test_malformed_json_file(tmp_path):
    invalid_file = tmp_path / "invalid.json"
    invalid_file.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_accounts(invalid_file)


@pytest.mark.parametrize(
    "invalid_data",
    [
        [],
        {"customers": []},
        {"accounts": "invalid"},
        {"accounts": None},
    ],
)
def test_invalid_dataset_structure(tmp_path, invalid_data):
    dataset_file = tmp_path / "invalid_structure.json"

    dataset_file.write_text(
        json.dumps(invalid_data),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):
        load_accounts(dataset_file)
