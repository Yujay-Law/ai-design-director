# AI Design Director Architecture

## Contents

1. Runtime modes
2. Stage ownership
3. Complex-scene routing
4. Data contracts
5. Validation
6. Extension points

## Runtime Modes

The skill selects workflow depth before discovery:

- **Quick**: one asset, prompt rewrite, simple model suggestion, or direct generation. Uses a compact internal brief and asks at most one blocking question.
- **Director**: brand-sensitive, multi-asset, print, exact text/layout, or explicitly structured work. Uses checkpoints and approval gates.
- **Review**: evaluates a supplied image. Requires observable image evidence and supports an `uncertain` verdict.

## Stage Ownership

Each stage owns one kind of decision:

| Stage | Owns | Must not own |
|---|---|---|
| 0 | mode, context, actual runtime access, data freshness | creative direction |
| 1 | missing requirements and scene complexity | model selection |
| 1B | risk score, scene graph, and production route | model selection or prompt wording |
| 2 | pre-model Design Brief and C-ID commitments | recommended model or lens |
| 3 | model ranking, access route, feasibility | prompt wording |
| 4 | creative lens, variable filling, prompt validation | invented requirements |
| 4B | tool execution or manual handoff | claims about tools not called |
| 5 | observable image review and revision path | fabricated visual evidence |
| 6 | post-processing operations | delivery requirements |
| 7 | export variants, naming, checkpoint manifest | new creative requirements |

This boundary removes the previous circular dependency in which the Stage 2 brief required a recommendation produced by Stage 3.

## Complex-Scene Routing

`complex_scene_strategy.json` scores thirteen dimensions: numeracy, attribute binding, spatial relations, occlusion and depth, anatomy, interaction, exact symbols, brand geometry, material physics, visual density, identity consistency, edit preservation, and technical structure.

The score selects one of five routes:

| Route | Use |
|---|---|
| `direct_generation` | Low-risk scenes; generate a small candidate set and review |
| `candidate_and_repair` | A coherent whole is likely, but local defects are expected |
| `structure_guided_generation` | Layout, pose, depth, segmentation, sketch, reference, or regional controls are needed |
| `layered_semantic_composite` | Hero subjects, interacting groups, background, and effects need separate responsibility |
| `hybrid_asset_pipeline` | Exact text, logos, data, UI, geometry, or authoritative technical structure must remain deterministic |

Hard overrides establish minimum routes for exact deterministic content, technical authority, dense human interaction, multi-image continuity, and localized edits.

Fragment by semantic responsibility. Generate every individual only when identity, pose, reference, edit boundary, or approval requires it. Otherwise keep interacting subjects in small groups and distant repeated elements aggregated.

## Data Contracts

### Design Brief

The pre-model brief is the requirement contract. It contains project intent, audience, delivery context, visual direction, commitments, exclusions, composition guidance, and output specifications.

Every required visual element has a stable commitment ID:

```json
{"id":"C1","type":"subject","description":"...","priority":"critical"}
```

Stage 3 appends the selected model. Stage 4 appends the creative lens. These fields are conditional in `design_brief_templates.json` and are not part of the Stage 2 gate.

### Prompt Variables

`prompt_variable_schema.json` declares every variable used by `prompt_templates.json`. Each entry defines ordered sources, whether safe inference is allowed, and a fallback. A final prompt containing `{{...}}` is invalid.

When adding or renaming a template variable, update the variable schema in the same change.

### Scene Graph

`scene_graph_schema.json` translates complex requirements into entities, counts, visibility tiers, relations, depth layers, generation modes, deterministic assets, protected regions, and QA questions. Create it before model selection for structure-guided, layered, and hybrid routes.

The graph is a planning and verification artifact, not a demand to decompose every pixel. Its detail should stop when the route and review criteria are unambiguous.

### Model Registry

`models.json` stores model-family snapshots, not timeless facts. `api_available` means that a provider may offer an API; it does not prove that the current runtime has credentials or a callable tool.

Before a current recommendation, use the freshness policy and official provider sources when available. Store the exact model variant and source URLs when verifying an entry.

## Validation

Run both validators after changes:

```text
python scripts/validate_skill.py
python <skill-creator>/scripts/quick_validate.py <skill-folder>
```

`validate_skill.py` checks:

- all JSON files parse;
- active models have ratings and templates;
- prompt variables are declared;
- prompt templates do not contain unapproved banned phrases;
- the pre-model brief has no Stage 3 dependency;
- freshness metadata exists.
- route ranges are contiguous and overrides reference valid routes;
- scene-graph fields and complexity sections exist;
- representative scene profiles select the intended production route.

Forward-test at least these scenarios after major changes:

1. A one-line request for a single image reaches generation without a long interview.
2. A brand poster with exact text produces separate commitments and a confirmed Director-mode brief.
3. A Midjourney request omits unverified version flags.
4. A supplied low-resolution image produces `uncertain` findings instead of invented detail.
5. A small multi-object layout routes to candidate-and-repair.
6. A reflective branded product scene routes to structure-guided generation.
7. Dense group sports route to layered semantic compositing.
8. A poster with exact brand text routes to the hybrid asset pipeline.

## Extension Points

- Add a model: edit `models.json`, `model_capabilities.json`, and `prompt_templates.json`.
- Add a prompt variable: edit `prompt_variable_schema.json` in the same change.
- Add a project type: edit `interview_modules.json` and `project_type_weights.json`.
- Add a delivery platform: edit `export_mappings.json` and the platform choices in discovery.
- Add post-processing: edit `post_processing_mappings.json` and its discovery trigger.
- Add a creative lens: edit `creative_lenses.json`; keep model compatibility explicit.
- Add a risk dimension or route: edit `complex_scene_strategy.json`, update routing tests, and keep route score ranges contiguous.
- Change the scene graph: edit `scene_graph_schema.json` and update validation in the same change.

Keep the orchestration in `SKILL.md` concise. Put detailed schemas and model facts in configuration, deterministic checks in scripts, and long rationale in references.
