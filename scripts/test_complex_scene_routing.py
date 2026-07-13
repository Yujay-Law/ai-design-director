#!/usr/bin/env python3
"""Regression tests for representative complex-scene routing decisions."""

from __future__ import annotations

from score_complex_scene import DEFAULT_CONFIG, load_json, score_profile


CASES = [
    (
        "simple_landscape",
        {"severities": {"materials_and_physics": 1}},
        "direct_generation",
    ),
    (
        "small_multi_object_layout",
        {
            "severities": {
                "numeracy": 2,
                "attribute_binding": 2,
                "spatial_relationships": 2,
            }
        },
        "candidate_and_repair",
    ),
    (
        "glass_product_scene",
        {
            "severities": {
                "spatial_relationships": 1,
                "brand_or_exact_geometry": 2,
                "materials_and_physics": 3,
            }
        },
        "structure_guided_generation",
    ),
    (
        "group_sports",
        {
            "severities": {
                "numeracy": 2,
                "spatial_relationships": 2,
                "occlusion_and_depth": 2,
                "human_anatomy": 3,
                "dynamic_interaction": 2,
                "visual_density": 2,
            },
            "override_ids": ["dense_human_interaction"],
        },
        "layered_semantic_composite",
    ),
    (
        "exact_brand_poster",
        {
            "severities": {
                "exact_text_and_symbols": 3,
                "brand_or_exact_geometry": 3,
            },
            "override_ids": ["exact_deterministic_content"],
        },
        "hybrid_asset_pipeline",
    ),
    (
        "single_region_edit",
        {
            "severities": {"edit_preservation": 3},
            "override_ids": ["localized_edit"],
        },
        "candidate_and_repair",
    ),
    (
        "character_series",
        {
            "severities": {
                "attribute_binding": 1,
                "identity_consistency": 3,
            },
            "override_ids": ["continuity_series"],
        },
        "structure_guided_generation",
    ),
]


def main() -> int:
    config = load_json(DEFAULT_CONFIG)
    failures = []
    for name, profile, expected in CASES:
        actual = score_profile(profile, config)["selected_route"]
        if actual != expected:
            failures.append(f"{name}: expected {expected}, got {actual}")
        else:
            print(f"PASS: {name} -> {actual}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    print(f"PASS: {len(CASES)} routing scenarios")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
