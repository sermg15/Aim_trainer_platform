import pytest

from analyzer.session_analyzer import calculate_summary

def test_calculate_summary():
    session = {
        "targets": [
            {"result": "hit"}
        ] * 7 + [
            {"result": "timeout"}
        ] * 3,

        "clicks": [
            {"hit": True}
        ] * 7 + [
            {"hit": False}
        ]
    }

    result = calculate_summary(session)

    assert result["totalTargets"] == 9
    assert result["targetsHit"] == 7
    assert result["targetsTimeout"] == 3

    assert result["totalClicks"] == 8
    assert result["successfulClicks"] == 7
    assert result["missedClicks"] == 1

    assert result["accuracyPercent"] == pytest.approx(87.5)
    assert result["hitRatePercent"] == pytest.approx(70.0)

def test_calculate_summary_without_clicks():
    session = {
        "targets": [
            {"result": "timeout"}
        ] * 10,

        "clicks": []
    }

    result = calculate_summary(session)

    assert result["totalTargets"] == 10
    assert result["targetsHit"] == 0
    assert result["targetsTimeout"] == 10

    assert result["totalClicks"] == 0
    assert result["successfulClicks"] == 0
    assert result["missedClicks"] == 0

    assert result["accuracyPercent"] is None
    assert result["hitRatePercent"] == 0.0