import pytest

from analyzer.session_analyzer import (
    calculate_summary,
    calculate_reaction_times
)

## -------------------
## Summary Tests:
## -------------------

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

    assert result["totalTargets"] == 10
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

## -------------------
## Reaction Time Tests:
## -------------------

def test_calculate_reaction_times():
    session = {
        "targets": [
            {"result": "hit", "reactionTimeMs": 200.0},
            {"result": "hit", "reactionTimeMs": 300.0},
            {"result": "hit", "reactionTimeMs": 400.0},
            {"result": "hit", "reactionTimeMs": 500.0},
            {"result": "hit", "reactionTimeMs": 600.0},
            {"result": "timeout", "reactionTimeMs": None}
        ]
    }

    result = calculate_reaction_times(session)

    assert result["sampleCount"] == 5
    assert result["averageMs"] == pytest.approx(400.0)
    assert result["medianMs"] == pytest.approx(400.0)
    assert result["minMs"] == pytest.approx(200.0)
    assert result["maxMs"] == pytest.approx(600.0)

    assert result["standardDeviationMs"] == pytest.approx(
        141.421356
    )

def test_calculate_reaction_times_without_hits():
    session = {
        "targets": [
            {"result": "timeout", "reactionTimeMs": None}
        ] * 10
    }

    result = calculate_reaction_times(session)

    assert result["sampleCount"] == 0
    assert result["averageMs"] is None
    assert result["medianMs"] is None
    assert result["minMs"] is None
    assert result["maxMs"] is None
    assert result["standardDeviationMs"] is None

def test_calculate_reaction_times_single_hit():
    session = {
        "targets": [
            {"result": "hit", "reactionTimeMs": 350.0},
            {"result": "timeout", "reactionTimeMs": None}
        ]
    }

    result = calculate_reaction_times(session)

    assert result["sampleCount"] == 1
    assert result["averageMs"] == pytest.approx(350.0)
    assert result["medianMs"] == pytest.approx(350.0)
    assert result["minMs"] == pytest.approx(350.0)
    assert result["maxMs"] == pytest.approx(350.0)
    assert result["standardDeviationMs"] == pytest.approx(0.0)