#!/usr/bin/env python3
"""Validate cross-file contracts for the AI Design Director skill."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
VAR_RE = re.compile(r"\{\{([^{}]+)\}\}")


def load_json(name: str):
    path = CONFIG / name
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"{name}: {exc}") from exc


def iter_templates(prompt_config: dict):
    for model_id, model_config in prompt_config.items():
        if model_id.startswith("$") or model_id.startswith("_"):
            continue
        for category_id, category in model_config.get("categories", {}).items():
            yield model_id, category_id, category.get("template", "")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    json_files = sorted(CONFIG.glob("*.json"))
    loaded: dict[str, dict] = {}
    for path in json_files:
        try:
            loaded[path.name] = load_json(path.name)
        except ValueError as exc:
            errors.append(str(exc))

    required = {
        "models.json",
        "model_capabilities.json",
        "project_type_weights.json",
        "complex_scene_strategy.json",
        "scene_graph_schema.json",
        "prompt_templates.json",
        "prompt_variable_schema.json",
        "interview_modules.json",
        "design_brief_templates.json",
        "ban_registry.json",
        "creative_lenses.json",
        "export_mappings.json",
        "post_processing_mappings.json",
    }
    missing = sorted(required - loaded.keys())
    errors.extend(f"missing configuration: {name}" for name in missing)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    model_config = loaded["models.json"]
    models = model_config.get("models", [])
    model_ids = {model.get("id") for model in models}
    active_ids = {model.get("id") for model in models if model.get("status") == "active"}
    rating_ids = set(loaded["model_capabilities.json"].get("model_ratings", {}))
    prompt_config = loaded["prompt_templates.json"]
    prompt_model_ids = {
        key for key in prompt_config if not key.startswith("$") and not key.startswith("_")
    }

    for model_id in sorted(active_ids - rating_ids):
        errors.append(f"active model has no capability ratings: {model_id}")
    for model_id in sorted(active_ids - prompt_model_ids):
        errors.append(f"active model has no prompt templates: {model_id}")
    for model_id in sorted((rating_ids | prompt_model_ids) - model_ids):
        errors.append(f"configuration references unknown model: {model_id}")

    if not model_config.get("freshness_policy"):
        errors.append("models.json has no freshness_policy")
    if "last_verified" not in model_config:
        errors.append("models.json has no last_verified field")
    for model in models:
        if model.get("status") == "active" and not model.get("verification_status"):
            errors.append(f"active model has no verification_status: {model.get('id')}")

    variable_config = loaded["prompt_variable_schema.json"]
    declared_vars = set(variable_config.get("variables", {}))
    used_vars: set[str] = set()
    template_records = list(iter_templates(prompt_config))
    for model_id, category_id, template in template_records:
        markers = {match.group(1).strip() for match in VAR_RE.finditer(template)}
        section_markers = sorted(marker for marker in markers if marker.startswith(("#", "/")))
        if section_markers:
            errors.append(
                f"unsupported section markers in {model_id}/{category_id}: "
                + ", ".join(section_markers)
            )
        used_vars.update(marker for marker in markers if not marker.startswith(("#", "/")))

    for variable in sorted(used_vars - declared_vars):
        errors.append(f"template variable is not declared: {variable}")
    for variable in sorted(declared_vars - used_vars):
        warnings.append(f"declared variable is currently unused: {variable}")

    ban_config = loaded["ban_registry.json"]
    banned_phrases = {
        phrase.lower()
        for phrase in ban_config.get("categories", {})
        .get("banned_cliche_phrases", {})
        .get("phrases", [])
    }
    allowed_terms = {
        term.lower(): set(rule.get("models", []))
        for term, rule in ban_config.get("allowed_model_terms", {}).items()
    }
    for model_id, category_id, template in template_records:
        lowered = template.lower()
        for phrase in sorted(banned_phrases):
            if phrase not in lowered:
                continue
            if model_id in allowed_terms.get(phrase, set()):
                continue
            errors.append(
                f"template contains unapproved banned phrase {phrase!r}: "
                f"{model_id}/{category_id}"
            )

    brief = loaded["design_brief_templates.json"].get("design_brief", {})
    sections = {section.get("id"): section for section in brief.get("sections", [])}
    for section_id in ("recommended_model", "creative_lens"):
        if sections.get(section_id, {}).get("priority") == "required":
            errors.append(f"{section_id} must not be required during the pre-model brief")
    for check in brief.get("post_brief_validation", {}).get("checks", []):
        if "model recommendation" in check.lower():
            errors.append("pre-model brief validation depends on Stage 3 model recommendation")
    if sections.get("complexity_and_production_route", {}).get("priority") != "required":
        errors.append("complexity_and_production_route must be required in the pre-model brief")
    if sections.get("scene_graph", {}).get("priority") != "conditional":
        errors.append("scene_graph must be conditional in the pre-model brief")

    strategy = loaded["complex_scene_strategy.json"]
    dimensions = strategy.get("risk_dimensions", {})
    if not dimensions:
        errors.append("complex_scene_strategy.json defines no risk dimensions")
    for dimension_id, dimension in dimensions.items():
        weight = dimension.get("weight")
        if not isinstance(weight, int) or weight <= 0:
            errors.append(f"invalid risk weight for {dimension_id}: {weight!r}")

    routes = strategy.get("scoring", {}).get("routes", [])
    route_ids = [route.get("id") for route in routes]
    if len(route_ids) != len(set(route_ids)):
        errors.append("complex scene route IDs must be unique")
    expected_min = 0
    for route in routes:
        if route.get("score_min") != expected_min:
            errors.append(
                f"route {route.get('id')} must start at {expected_min}, "
                f"got {route.get('score_min')}"
            )
        if route.get("score_max", -1) < route.get("score_min", 0):
            errors.append(f"invalid score range for route {route.get('id')}")
        expected_min = route.get("score_max", -1) + 1

    override_ids = []
    for override in strategy.get("hard_overrides", []):
        override_ids.append(override.get("id"))
        if override.get("minimum_route") not in route_ids:
            errors.append(
                f"override {override.get('id')} references unknown route: "
                f"{override.get('minimum_route')}"
            )
    if len(override_ids) != len(set(override_ids)):
        errors.append("complex scene hard override IDs must be unique")

    scene_graph = loaded["scene_graph_schema.json"].get("scene_graph_template", {})
    required_scene_fields = {
        "layers",
        "entities",
        "relations",
        "deterministic_assets",
        "protected_regions",
        "qa_questions",
    }
    missing_scene_fields = sorted(required_scene_fields - scene_graph.keys())
    for field in missing_scene_fields:
        errors.append(f"scene graph template is missing field: {field}")

    for script_name in ("score_complex_scene.py", "test_complex_scene_routing.py"):
        if not (ROOT / "scripts" / script_name).exists():
            errors.append(f"missing complex scene script: {script_name}")

    skill_path = ROOT / "SKILL.md"
    if not skill_path.exists():
        errors.append("missing SKILL.md")
    else:
        skill_text = skill_path.read_text(encoding="utf-8")
        frontmatter_match = re.match(r"^---\n(.*?)\n---\n", skill_text, re.DOTALL)
        if not frontmatter_match:
            errors.append("SKILL.md has invalid YAML frontmatter boundaries")
        else:
            frontmatter_lines = [
                line for line in frontmatter_match.group(1).splitlines() if line.strip()
            ]
            keys = {line.split(":", 1)[0].strip() for line in frontmatter_lines if ":" in line}
            if keys != {"name", "description"}:
                errors.append(
                    "SKILL.md frontmatter must contain only name and description; "
                    f"found: {', '.join(sorted(keys))}"
                )
            name_match = re.search(r"^name:\s*([^\n]+)$", frontmatter_match.group(1), re.MULTILINE)
            description_match = re.search(
                r"^description:\s*([^\n]+)$", frontmatter_match.group(1), re.MULTILINE
            )
            name = name_match.group(1).strip().strip('"\'') if name_match else ""
            description = (
                description_match.group(1).strip().strip('"\'') if description_match else ""
            )
            if not re.fullmatch(r"[a-z0-9-]{1,64}", name):
                errors.append(f"invalid skill name: {name!r}")
            if not description or len(description) > 1024 or "<" in description or ">" in description:
                errors.append("invalid or oversized skill description")
        if len(skill_text.splitlines()) > 500:
            warnings.append("SKILL.md exceeds the recommended 500-line limit")

    openai_yaml = ROOT / "agents" / "openai.yaml"
    if not openai_yaml.exists():
        warnings.append("agents/openai.yaml is missing")
    else:
        yaml_text = openai_yaml.read_text(encoding="utf-8")
        if "$ai-design-director" not in yaml_text:
            errors.append("agents/openai.yaml default_prompt must mention $ai-design-director")

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        print(f"FAIL: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(
        "PASS: "
        f"{len(json_files)} JSON files, {len(active_ids)} active models, "
        f"{len(template_records)} prompt templates, {len(used_vars)} variables"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
