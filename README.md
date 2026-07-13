# AI Design Director

AI Design Director is a portable agent skill for directing image work from initial intent through complexity assessment, scene planning, generation or compositing, visual review, repair, post-processing, and export.

It supports two workflow depths:

- **Quick mode** for a single image, prompt rewrite, or fast model suggestion. It infers defaults, asks at most one blocking question, and generates immediately when a compatible image tool is available.
- **Director mode** for logos, campaigns, brand systems, multi-asset sets, print work, and exact layout or text requirements. It uses a pre-model Design Brief, traceable commitment IDs, model scoring, prompt validation, two-pass review, and delivery checkpoints.

Every generation request receives a compositional risk assessment. Simple scenes remain fast. Complex scenes are routed to candidate-and-repair, structure-guided generation, layered semantic compositing, or a hybrid pipeline that keeps exact text, logos, data, UI, and technical geometry in deterministic tools.

## Structure

```text
ai-design-director/
  SKILL.md
  agents/openai.yaml
  config/
    models.json
    model_capabilities.json
    project_type_weights.json
    complex_scene_strategy.json
    scene_graph_schema.json
    prompt_templates.json
    prompt_variable_schema.json
    interview_modules.json
    design_brief_templates.json
    ban_registry.json
    creative_lenses.json
    export_mappings.json
    post_processing_mappings.json
  references/
  scripts/
    score_complex_scene.py
    test_complex_scene_routing.py
    validate_skill.py
```

## Validation

After changing a configuration file, run:

```text
python scripts/validate_skill.py
python scripts/test_complex_scene_routing.py
```

The validators check JSON parsing, active-model cross-references, prompt-variable coverage, ban-registry conflicts, model freshness metadata, route ranges and overrides, scene-graph structure, the Stage 2/Stage 3 dependency boundary, and representative complex-scene routing decisions.

## Extension

When adding a model, update `models.json`, `model_capabilities.json`, and `prompt_templates.json`. Add any new prompt variables to `prompt_variable_schema.json`. Update `export_mappings.json` only when delivery-platform behavior changes.

Model entries are snapshots, not live capability guarantees. Keep `last_verified`, `verification_status`, access requirements, and official source URLs current when model facts are refreshed.
