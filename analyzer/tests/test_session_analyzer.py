import pytest

from analyzer.session_analyzer import (
    calculate_summary,
    calculate_reaction_times,
    get_region,
    calculate_spatial_performance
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

## -------------------
## Spatial Performance Tests:
## -------------------

@pytest.mark.parametrize(
    "x, y, expected_region",
    [
        (0.1, 0.1, (0, 0)),
        (0.5, 0.1, (0, 1)),
        (0.9, 0.1, (0, 2)),

        (0.1, 0.5, (1, 0)),
        (0.5, 0.5, (1, 1)),
        (0.9, 0.5, (1, 2)),

        (0.1, 0.9, (2, 0)),
        (0.5, 0.9, (2, 1)),
        (0.9, 0.9, (2, 2))
    ]
)
def test_get_region(x, y, expected_region):
    assert get_region(x, y) == expected_region

@pytest.mark.parametrize(
    "x, y, expected_region",
    [
        (0.0, 0.0, (0, 0)),
        (1.0, 1.0, (2, 2)),
        (0.0, 1.0, (2, 0)),
        (1.0, 0.0, (0, 2)),

        (1 / 3, 0.1, (0, 1)),
        (2 / 3, 0.1, (0, 2)),
        (0.1, 1 / 3, (1, 0)),
        (0.1, 2 / 3, (2, 0))
    ]
)
def test_get_region_boundaries(x, y, expected_region):
    assert get_region(x, y) == expected_region

def test_calculate_spatial_performance():
    session = {
        "targets": [
            {
                "targetX": 0.1,
                "targetY": 0.1,
                "result": "hit",
                "reactionTimeMs": 300.0
            },
            {
                "targetX": 0.2,
                "targetY": 0.23,
                "result": "timeout",
                "reactionTimeMs": None
            },
            {
                "targetX": 0.9,
                "targetY": 0.9,
                "result": "hit",
                "reactionTimeMs": 500.0
            }
        ],

        "clicks": [
            {"posX": 0.1, "posY": 0.1, "hit": True},
            {"posX": 0.15, "posY": 0.16, "hit": False},
            {"posX": 0.9, "posY": 0.9, "hit": True}
        ]
    }

    result = calculate_spatial_performance(session)

    assert len(result) == 9

    regions = {
        (region["row"], region["column"]): region
        for region in result
    }

    # Región inferior izquierda
    region = regions[(0, 0)]

    assert region["totalTargets"] == 2
    assert region["targetsHit"] == 1
    assert region["targetsTimeout"] == 1
    assert region["totalClicks"] == 2
    assert region["successfulClicks"] == 1
    assert region["missedClicks"] == 1
    assert region["accuracyPercent"] == pytest.approx(50.0)
    assert region["hitRatePercent"] == pytest.approx(50.0)
    assert region["averageReactionTimeMs"] == pytest.approx(
        300.0
    )

    # Región superior derecha
    region = regions[(2, 2)]

    assert region["totalTargets"] == 1
    assert region["targetsHit"] == 1
    assert region["targetsTimeout"] == 0
    assert region["totalClicks"] == 1
    assert region["successfulClicks"] == 1
    assert region["missedClicks"] == 0
    assert region["accuracyPercent"] == pytest.approx(100.0)
    assert region["hitRatePercent"] == pytest.approx(100.0)
    assert region["averageReactionTimeMs"] == pytest.approx(
        500.0
    )

    # Coherencia de los totales
    assert sum(r["totalTargets"] for r in result) == 3
    assert sum(r["totalClicks"] for r in result) == 3

def test_calculate_spatial_performance_empty_regions():
    session = {
        "targets": [],
        "clicks": []
    }

    result = calculate_spatial_performance(session)

    assert len(result) == 9

    for region in result:
        assert region["totalTargets"] == 0
        assert region["targetsHit"] == 0
        assert region["targetsTimeout"] == 0

        assert region["totalClicks"] == 0
        assert region["successfulClicks"] == 0
        assert region["missedClicks"] == 0

        assert region["accuracyPercent"] is None
        assert region["hitRatePercent"] is None
        assert region["averageReactionTimeMs"] is None