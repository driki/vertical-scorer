import pytest
from verticalscorer.scorer import Scorer, Vertical

@pytest.fixture
def scorer(tmp_path):
    return Scorer(verticals=[
        Vertical("payments", stage="live", weight=1.0, revenue_proximity=1.0,
                 keywords=["payment", "checkout", "billing"]),
        Vertical("lending", stage="pilot", weight=0.7, revenue_proximity=0.5,
                 keywords=["loan", "lending", "credit"]),
        Vertical("insurance", stage="idea", weight=0.3, revenue_proximity=0.1,
                 keywords=["insurance", "underwriting", "policy"]),
    ], db_path=str(tmp_path / "test.db"))

def test_detect_payments(scorer):
    touched = scorer.detect_verticals({"feature": "payment flow"})
    assert "payments" in touched

def test_detect_multiple(scorer):
    touched = scorer.detect_verticals(text="payment integration with lending api")
    assert "payments" in touched and "lending" in touched

def test_score_high_priority(scorer):
    r = scorer.score("feature", "checkout-v2", detail="new payment checkout",
                     technical_score=0.8, scope="vertical")
    assert r["business_score"] > 0.5
    assert "payments" in r["touched_verticals"]

def test_score_low_priority(scorer):
    r = scorer.score("research", "insurance-poc", detail="insurance prototype",
                     technical_score=0.8, scope="vertical")
    assert r["business_score"] < 0.4

def test_platform_scope_touches_all(scorer):
    r = scorer.score("infra", "ci-pipeline", technical_score=0.5, scope="platform")
    assert len(r["touched_verticals"]) == 3

def test_priorities(scorer):
    p = scorer.priorities()
    assert p[0]["vertical"] == "payments"
    assert p[0]["weight"] == 1.0

def test_focus_report(scorer):
    r = scorer.focus_report()
    assert "payments" in r["message"]
    assert len(r["focus"]) >= 1
    assert len(r["defer"]) >= 1

def test_history(scorer):
    scorer.score("feature", "x", technical_score=0.5)
    h = scorer.history()
    assert len(h) == 1

def test_no_verticals_detected(scorer):
    r = scorer.score("misc", "random-task", detail="unrelated work", technical_score=0.5)
    assert r["vertical_multiplier"] == 0.3
    assert r["touched_verticals"] == []

def test_revenue_proximity_bonus(scorer):
    # Live vertical (high rev proximity) should score higher than idea (low)
    r1 = scorer.score("feature", "pay", detail="payment feature", technical_score=0.8)
    r2 = scorer.score("feature", "ins", detail="insurance feature", technical_score=0.8)
    assert r1["business_score"] > r2["business_score"]
