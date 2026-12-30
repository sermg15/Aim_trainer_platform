import statistics
import argparse
import json
import sys

from pathlib import Path
from DevOps.json_validation.validate_json import (
    validate_session_data,
    load_json
)

def calculate_summary(session):
    targets = session["targets"]
    clicks = session["clicks"]

    total_targets = len(targets)

    targets_hit = 0
    for target in targets:
        if target["result"] == "hit":
            targets_hit += 1

    targets_timeout = 0
    for target in targets:
        if target["result"] == "timeout":
            targets_timeout += 1

    total_clicks = len(clicks)

    successful_clicks = 0
    for click in clicks:
        if click["hit"]:
            successful_clicks += 1

    missed_clicks = total_clicks - successful_clicks

    accuracy = (
        successful_clicks / total_clicks * 100
        if total_clicks > 0 else None
    )

    hit_rate = (
        targets_hit / total_targets * 100
        if total_targets > 0 else None
    )

    return {
        "totalTargets": total_targets,
        "targetsHit": targets_hit,
        "targetsTimeout": targets_timeout,
        "totalClicks": total_clicks,
        "successfulClicks": successful_clicks,
        "missedClicks": missed_clicks,
        "accuracyPercent": accuracy,
        "hitRatePercent": hit_rate
    }

def calculate_reaction_times(session):
    reaction_times = [
        target["reactionTimeMs"]
        for target in session["targets"]
        if target["result"] == "hit"
    ]

    if not reaction_times:
        return {
            "sampleCount": 0,
            "averageMs": None,
            "medianMs": None,
            "minMs": None,
            "maxMs": None,
            "standardDeviationMs": None
        }

    return {
        "sampleCount": len(reaction_times),
        "averageMs": statistics.mean(reaction_times),
        "medianMs": statistics.median(reaction_times),
        "minMs": min(reaction_times),
        "maxMs": max(reaction_times),
        "standardDeviationMs": statistics.pstdev(reaction_times)
    }

def get_region(x, y):
    column = min(int(x * 3), 2)
    row = min(int(y * 3), 2)

    return row, column

def calculate_spatial_performance(session):
    regions = {}

    # Inicializar las nueve regiones
    for row in range(3):
        for column in range(3):
            regions[(row, column)] = {
                "targets": [],
                "clicks": []
            }

    # Distribuir objetivos
    for target in session["targets"]:
        region = get_region(
            target["targetX"],
            target["targetY"]
        )

        regions[region]["targets"].append(target)

    # Distribuir clics
    for click in session["clicks"]:
        region = get_region(
            click["posX"],
            click["posY"]
        )

        regions[region]["clicks"].append(click)

    # Calcular las métricas de cada región
    results = []

    for (row, column), region_data in regions.items():
        summary = calculate_summary(region_data)
        reaction_times = calculate_reaction_times(region_data)

        results.append({
            "row": row,
            "column": column,
            **summary,
            "averageReactionTimeMs": reaction_times["averageMs"]
        })

    return results

def calculate_session_progression(session):
    targets = sorted(
        session["targets"],
        key=lambda target: target["spawnTimeMs"]
    )

    total_targets = len(targets)

    base_size, remainder = divmod(total_targets, 3)

    phases = ["start", "middle", "end"]

    results = []
    start_index = 0

    for index, phase in enumerate(phases):

        group_size = base_size

        if index < remainder:
            group_size += 1

        end_index = start_index + group_size

        group = targets[start_index:end_index]

        targets_hit = sum(
            1 for target in group
            if target["result"] == "hit"
        )

        targets_timeout = len(group) - targets_hit

        hit_rate = (
            targets_hit / len(group) * 100
            if len(group) > 0 else None
        )

        reaction_times = calculate_reaction_times({
            "targets": group
        })

        results.append({
            "phase": phase,
            "firstTargetNumber": start_index + 1,
            "lastTargetNumber": end_index,
            "totalTargets": len(group),
            "targetsHit": targets_hit,
            "targetsTimeout": targets_timeout,
            "hitRatePercent": hit_rate,
            "averageReactionTimeMs": reaction_times["averageMs"]
        })

        start_index = end_index

    return results

class SessionValidationError(ValueError):
    pass

def analyze_session(session):
    errors = validate_session_data(session)

    if errors:
        raise SessionValidationError("\n".join(errors))
    
    return {
        "analysisVersion": "1.0",
        "sessionId": session["sessionId"],
        "playerId": session["playerId"],
        "timestamp": session["timestamp"],

        "settings": {
            "maxTargets": session["maxTargets"],
            "targetSize": session["targetSize"],
            "targetLifetimeSeconds": session["targetLifetimeSeconds"]
        },

        "summary": calculate_summary(session),
        "reactionTimes": calculate_reaction_times(session),
        "spatialPerformance": calculate_spatial_performance(session),
        "sessionProgression": calculate_session_progression(session)
    }

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("session_file")

    args = parser.parse_args()
    session_path = Path(args.session_file)

    try:
        session = load_json(session_path)
        results = analyze_session(session)

    except json.JSONDecodeError as error:
        print(f"JSON inválido: {error}", file=sys.stderr)
        return 1

    except OSError as error:
        print(f"Error al leer un archivo: {error}", file=sys.stderr)
        return 1

    except SessionValidationError as error:
        print(f"Sesión inválida:\n{error}", file=sys.stderr)
        return 1

    print(json.dumps(results, indent=4, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    sys.exit(main())