#!/usr/bin/env python3
"""Score a complex image scene and select a production route."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "config" / "complex_scene_strategy.json"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def choose_route(score: int, routes: list[dict]) -> str:
    for route in routes:
        if route["score_min"] <= score <= route["score_max"]:
            return route["id"]
    raise ValueError(f"No route covers risk score {score}")


def score_profile(profile: dict, config: dict) -> dict:
    dimensions = config["risk_dimensions"]
    severities = profile.get("severities", {})
    contributions: dict[str, dict] = {}

    unknown = sorted(set(severities) - set(dimensions))
    if unknown:
        raise ValueError(f"Unknown risk dimensions: {', '.join(unknown)}")

    score = 0
    for dimension_id, severity in severities.items():
        if not isinstance(severity, int) or severity < 0 or severity > 3:
            raise ValueError(f"Severity for {dimension_id} must be an integer from 0 to 3")
        weight = dimensions[dimension_id]["weight"]
        contribution = severity * weight
        score += contribution
        contributions[dimension_id] = {
            "severity": severity,
            "weight": weight,
            "contribution": contribution,
        }

    routes = config["scoring"]["routes"]
    route_order = {route["id"]: index for index, route in enumerate(routes)}
    selected_route = choose_route(score, routes)

    overrides_by_id = {item["id"]: item for item in config.get("hard_overrides", [])}
    override_ids = profile.get("override_ids", [])
    unknown_overrides = sorted(set(override_ids) - set(overrides_by_id))
    if unknown_overrides:
        raise ValueError(f"Unknown override IDs: {', '.join(unknown_overrides)}")

    applied_overrides = []
    for override_id in override_ids:
        override = overrides_by_id[override_id]
        minimum_route = override["minimum_route"]
        if route_order[minimum_route] > route_order[selected_route]:
            selected_route = minimum_route
        applied_overrides.append(
            {
                "id": override_id,
                "minimum_route": minimum_route,
                "condition": override["condition"],
            }
        )

    selected = next(route for route in routes if route["id"] == selected_route)
    return {
        "risk_score": score,
        "selected_route": selected_route,
        "dimension_contributions": contributions,
        "applied_overrides": applied_overrides,
        "workflow": selected["workflow"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Score compositional image risk from a JSON profile."
    )
    parser.add_argument("profile", type=Path, help="JSON file with severities and override_ids")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()

    result = score_profile(load_json(args.profile), load_json(args.config))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
