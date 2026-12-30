import pytest
import json

from analyzer.session_analyzer import (
    calculate_summary,
    calculate_reaction_times,
    get_region,
    calculate_spatial_performance,
    calculate_session_progression,
    analyze_session
)
from analyzer.session_analyzer import SessionValidationError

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

## -------------------
## Performance Progression Tests:
## -------------------

@pytest.fixture
def reference_session():
    reaction_times = [
        100.0, 300.0, None, None,
        400.0, 500.0, 600.0,
        None, 700.0, 900.0
    ]

    targets = []
    clicks = []

    for index, reaction_time in enumerate(reaction_times):
        spawn_time = index * 2000.0
        hit = reaction_time is not None

        if index < 4:
            x, y = 0.1, 0.1
        elif index < 7:
            x, y = 0.5, 0.5
        else:
            x, y = 0.9, 0.9

        targets.append({
            "targetId": index,
            "spawnTimeMs": spawn_time,
            "despawnTimeMs": spawn_time + (
                reaction_time if hit else 1500.0
            ),
            "targetX": x,
            "targetY": y,
            "result": "hit" if hit else "timeout",
            "reactionTimeMs": reaction_time
        })

        if hit:
            clicks.append({
                "timeMs": spawn_time + reaction_time,
                "posX": x,
                "posY": y,
                "hit": True,
                "targetId": index
            })

    # clic fallido
    clicks.insert(0, {
        "timeMs": 50.0,
        "posX": 0.2,
        "posY": 0.2,
        "hit": False,
        "targetId": None
    })

    return {
        "schemaVersion": "2.0",
        "sessionId": "20260101_120000_000",
        "playerId": "550e8400-e29b-41d4-a716-446655440000",
        "timestamp": "2026-01-01T12:00:00Z",
        "maxTargets": 10,
        "targetSize": 1.0,
        "targetLifetimeSeconds": 1.5,
        "targets": targets,
        "clicks": clicks
    }

def test_session_progression_metrics(reference_session):

    # Se comprueba que el analizador ordena correctamente
    reference_session["targets"].reverse()

    result = calculate_session_progression(reference_session)

    start, middle, end = result

    # Start
    assert start["firstTargetNumber"] == 1
    assert start["lastTargetNumber"] == 4
    assert start["totalTargets"] == 4
    assert start["targetsHit"] == 2
    assert start["targetsTimeout"] == 2
    assert start["hitRatePercent"] == pytest.approx(50.0)
    assert start["averageReactionTimeMs"] == pytest.approx(
        200.0
    )

    # Middle
    assert middle["firstTargetNumber"] == 5
    assert middle["lastTargetNumber"] == 7
    assert middle["totalTargets"] == 3
    assert middle["targetsHit"] == 3
    assert middle["targetsTimeout"] == 0
    assert middle["hitRatePercent"] == pytest.approx(100.0)
    assert middle["averageReactionTimeMs"] == pytest.approx(
        500.0
    )

    # End
    assert end["firstTargetNumber"] == 8
    assert end["lastTargetNumber"] == 10
    assert end["totalTargets"] == 3
    assert end["targetsHit"] == 2
    assert end["targetsTimeout"] == 1
    assert end["hitRatePercent"] == pytest.approx(
        66.6666667
    )
    assert end["averageReactionTimeMs"] == pytest.approx(
        800.0
    )

def test_session_progression_without_hits():
    session = {
        "targets": [
            {
                "spawnTimeMs": index * 2000.0,
                "result": "timeout",
                "reactionTimeMs": None
            }
            for index in range(10)
        ]
    }

    result = calculate_session_progression(session)

    for phase in result:
        assert phase["targetsHit"] == 0

        assert (
            phase["targetsTimeout"]
            == phase["totalTargets"]
        )

        assert phase["hitRatePercent"] == 0.0
        assert phase["averageReactionTimeMs"] is None

@pytest.mark.parametrize(
    "total_targets, expected_sizes",
    [
        (10, [4, 3, 3]),
        (20, [7, 7, 6]),
        (30, [10, 10, 10])
    ]
)
def test_session_progression_group_sizes(
    total_targets,
    expected_sizes
):
    session = {
        "targets": [
            {
                "spawnTimeMs": index * 2000.0,
                "result": "timeout",
                "reactionTimeMs": None
            }
            for index in range(total_targets)
        ]
    }

    result = calculate_session_progression(session)

    assert len(result) == 3

    assert [
        phase["totalTargets"] for phase in result
    ] == expected_sizes

    assert [
        phase["phase"] for phase in result
    ] == ["start", "middle", "end"]

    assert sum(
        phase["totalTargets"] for phase in result
    ) == total_targets

## -------------------
## Analysis Full Session Tests:
## -------------------

def test_analyze_session(reference_session):
    result = analyze_session(reference_session)

    # Comprobar metadatos
    assert result["analysisVersion"] == "1.0"

    assert (
        result["sessionId"]
        == reference_session["sessionId"]
    )

    assert (
        result["playerId"]
        == reference_session["playerId"]
    )

    assert (
        result["timestamp"]
        == reference_session["timestamp"]
    )

    assert result["settings"] == {
        "maxTargets": 10,
        "targetSize": 1.0,
        "targetLifetimeSeconds": 1.5
    }

    # Comprobar resumen general
    summary = result["summary"]

    assert summary["totalTargets"] == 10
    assert summary["targetsHit"] == 7
    assert summary["targetsTimeout"] == 3
    assert summary["totalClicks"] == 8
    assert summary["missedClicks"] == 1
    assert summary["accuracyPercent"] == pytest.approx(87.5)
    assert summary["hitRatePercent"] == pytest.approx(70.0)

    # Comprobar tiempos de reacción
    assert result["reactionTimes"]["sampleCount"] == 7

    assert result["reactionTimes"]["averageMs"] == (
        pytest.approx(500.0)
    )

    # Comprobar análisis espacial
    spatial = result["spatialPerformance"]

    assert len(spatial) == 9
    assert sum(r["totalTargets"] for r in spatial) == 10
    assert sum(r["targetsHit"] for r in spatial) == 7
    assert sum(r["totalClicks"] for r in spatial) == 8

    # Comprobar evolución
    progression = result["sessionProgression"]

    assert len(progression) == 3
    assert sum(p["totalTargets"] for p in progression) == 10
    assert sum(p["targetsHit"] for p in progression) == 7

    # Comprobar que el resultado es serializable a JSON
    serialized = json.dumps(result, allow_nan=False)
    deserialized = json.loads(serialized)

    assert deserialized == result

## -------------------
## Validation Tests:
## -------------------

def test_analyze_session_invalid_schema(reference_session):
    del reference_session["targetSize"]

    with pytest.raises(SessionValidationError, match="targetSize"):
        analyze_session(reference_session)

def test_analyze_session_invalid_logic(reference_session):
    reference_session["maxTargets"] = 11

    with pytest.raises(SessionValidationError, match="maxTargets"):
        analyze_session(reference_session)