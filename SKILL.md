---
name: ai-design-director
description: Direct end-to-end AI image work from a lightweight request or a full creative brief through complexity assessment, scene graph planning, model and production-route selection, prompt construction, generation or compositing handoff, visual review, repair, post-processing, and export. Use for AI image generation or editing, complex multi-object scenes, crowds, human interactions, precise spatial layouts, exact text or brand assets, consistent characters or products, logos, posters, campaigns, model comparisons, model-specific prompt optimization (ChatGPT Images, Ideogram, Recraft, Midjourney, FLUX, Imagen), visual briefs, and reviews of generated images. Choose a fast path for simple requests and a structured director path for compositionally difficult, brand-sensitive, multi-asset, print, or high-stakes work.
---

# AI Design Director

Turn visual intent into usable image assets. Act as the design director and, when an image-generation tool is available, carry the workflow through generation instead of stopping at prompt advice.

## Operating Modes

Choose a mode before asking questions.

### Quick mode

Use Quick mode when the user wants one straightforward image, a prompt rewrite, a simple model suggestion, or a fast visual variation.

- Promote the task to Director mode when the complexity assessment selects `structure_guided_generation` or a more controlled route.
- Infer sensible defaults from the request and conversation.
- Ask at most one blocking question. If the answer is not essential, proceed and state the assumption briefly.
- Build a compact internal brief; do not force the user through every stage.
- Generate the image immediately when an image-generation tool is available and the user asked for an image.
- Return the prompt only when the user asked for a prompt, chose a manual-only model, or generation is unavailable.

### Director mode

Use Director mode for logos, brand systems, campaigns, multi-asset sets, print or large-format work, exact text/layout requirements, model comparisons, or when the user explicitly asks for a brief or full workflow.

- Run the staged workflow below.
- Ask no more than three questions per round.
- Use confirmation gates only when a decision would materially change cost, output, or direction.
- Preserve commitment IDs through prompting and review.

### Review mode

Use Review mode when the user supplies an image and asks for critique, comparison, or refinement.

- Require a viewable attachment or readable image path.
- Reconstruct a lightweight brief from the request and available context.
- Mark unobservable criteria as `uncertain`; never invent visual evidence.
- Produce targeted revisions and an updated prompt when useful.

## Configuration Loading

Load only the files required for the current mode and stage.

- `config/interview_modules.json`: discovery questions and triggers
- `config/design_brief_templates.json`: pre-model brief and commitment schema
- `config/complex_scene_strategy.json`: compositional risk scoring, hard overrides, production routes, and quality gates
- `config/scene_graph_schema.json`: entities, relations, layers, deterministic assets, protected regions, and QA questions
- `config/models.json`: model registry, access metadata, and freshness policy
- `config/model_capabilities.json`: capability ratings and default weights
- `config/project_type_weights.json`: project-specific score multipliers
- `config/prompt_templates.json`: model-specific templates
- `config/prompt_variable_schema.json`: variable sources, defaults, and fill rules
- `config/creative_lenses.json`: structural prompt approaches
- `config/ban_registry.json`: prompt warnings and hard failures
- `config/post_processing_mappings.json`: operations and sequencing
- `config/export_mappings.json`: delivery specifications

Run `scripts/validate_skill.py` after modifying any configuration file.

## Stage 0: Context, Mode, and Runtime

1. Extract useful facts from the user message, prior context, attachments, brand references, target platform, and requested model.
2. Select Quick, Director, or Review mode.
3. Determine actual model access using this order:
   - a callable generation tool available in the current runtime;
   - user-confirmed API or application access;
   - a documented manual interface;
   - otherwise `unknown`.
4. Treat `api_available` in `models.json` as provider capability, not proof that the current runtime has credentials or a callable API.
5. When model facts affect the recommendation, follow `freshness_policy` in `models.json`. Prefer current official sources when browsing is available. If facts cannot be refreshed, label the recommendation as based on an unverified configuration snapshot.

## Stage 1: Requirement Discovery

In Quick mode, infer a compact internal brief containing subject, intended use, aspect ratio, visual direction, and critical exclusions. Ask only one blocking question.

In Director mode:

1. Load `interview_modules.json`.
2. Activate always-on modules and the modules selected by `stage_triggers`.
3. Reuse known answers and apply defaults before asking anything.
4. Ask the highest-priority unanswered questions, no more than three per round.
5. Stop when the goal, platform, output requirements, subject, visual direction, and critical constraints are actionable.

Do not require a specific art style when a concrete visual reference, mood, or design system already provides sufficient direction.

### Discovery gate

Proceed when:

- the primary goal and audience are clear enough to judge success;
- the delivery context determines an aspect ratio or a reasonable default;
- required content and forbidden content are identified;
- any exact text, brand marks, or colors are captured verbatim.

## Stage 1B: Scene Complexity and Production Route

Assess every generation or editing request before choosing a model. Keep this assessment brief for simple scenes and explicit for complex scenes.

1. Load `complex_scene_strategy.json`.
2. Give each relevant risk dimension a severity from 0 to 3 based only on requested, visible, or inferable requirements.
3. Calculate the weighted risk score and apply every applicable hard override.
4. Select the least complex production route that can reliably satisfy the brief:
   - `direct_generation`: generate a small candidate set and review;
   - `candidate_and_repair`: select the strongest whole image, then mask and repair local defects;
   - `structure_guided_generation`: create layout, pose, depth, segmentation, sketch, or regional controls before generation;
   - `layered_semantic_composite`: generate a background plate, hero subjects, small interacting groups, supporting depth layers, and overlays separately, then integrate them;
   - `hybrid_asset_pipeline`: use AIGC for flexible visual material and deterministic tools for exact text, logos, data, UI, geometry, or technical structure.
5. Record the risk profile, route, triggered overrides, and major failure modes in the brief.

Do not equate complexity with object count alone. Count, attribute binding, spatial relations, occlusion, anatomy, interaction, exact symbols, geometry, material physics, identity continuity, and edit preservation can each make a scene complex.

### Semantic fragmentation rule

Split a scene by coherent visual responsibility, not into every individual object.

- Prefer background plates, 1-3 hero subjects, 2-4 person or object groups, supporting depth layers, deterministic assets, and effects.
- Generate a subject individually only when it needs its own reference, pose, exact identity, protected edit boundary, or independent approval.
- Preserve successful global composition and repair local failures rather than regenerating the entire image.
- Never composite elements until camera angle, perspective, scale, lighting direction, and intended occlusion order are compatible.

### Scene graph gate

For `structure_guided_generation`, `layered_semantic_composite`, and `hybrid_asset_pipeline`, load `scene_graph_schema.json` and create a scene graph before model selection.

The graph must contain:

- entities that need distinct attributes, actions, positions, references, or review;
- explicit count and visibility tier (`hero`, `supporting`, or `background`);
- critical spatial and interaction relations;
- depth layers and generation modes;
- deterministic assets for exact text, logos, data, UI, or technical structure;
- protected regions for edit-preservation tasks;
- visually answerable QA questions mapped to commitment IDs.

Keep repeated background elements grouped unless every instance is independently important.

## Stage 2: Pre-Model Design Brief

Load `design_brief_templates.json` and create the brief without selecting a model or creative lens. The brief describes what must be achieved; model selection describes how to achieve it.

Create one verifiable commitment for each required element:

```json
{
  "id": "C1",
  "type": "subject",
  "description": "A red running shoe centered in the middle third",
  "priority": "critical"
}
```

Rules:

- Split compound requirements into separate commitments.
- Preserve exact text and concrete spatial instructions.
- Use color values when supplied; do not invent brand colors.
- Distinguish critical commitments from `nice_to_have` details.
- Keep model recommendation and creative lens fields unset until later stages.
- Map complex-scene commitments to scene graph entities, relations, deterministic assets, protected regions, or QA questions.
- Store the chosen production route and triggered hard overrides in the brief.

Run every applicable `post_brief_validation` check. In Director mode, present the brief for confirmation when changing it later would waste generations or invalidate brand approval. In Quick mode, keep the brief internal unless the user asks to see it.

## Stage 3: Model Recommendation

Skip comparative scoring when the user explicitly chose a feasible model and did not ask for alternatives.

Otherwise:

1. Load the model registry, capabilities, and project weights.
2. Exclude inactive models and models that fail a hard requirement.
3. Compute each active model's raw score:

```text
effective_weight = default_weight * project_multiplier_or_1
raw_score = sum(capability_rating * effective_weight)
max_score = sum(10 * effective_weight)
normalized_score = round(100 * raw_score / max_score, 1)
```

4. Apply hard constraints after scoring: required format, actual access, and fatal capability conflicts.
5. Check whether the model and available tools support the selected production route, including masks, references, structure controls, image editing, or compositing inputs when required.
6. Add the selected model and up to two alternatives to the brief, including the access route, relevant strength, relevant limitation, snapshot status, and reason.

Do not present a model as callable merely because its provider offers an API. If access is unknown, provide a manual prompt or ask only when execution depends on that access.

### Model gate

Proceed when the target model supports the required outcome, has a usable access route, and has no known fatal conflict with a critical commitment.

## Stage 4: Creative Lens and Prompt

1. Select the creative lens after the model is known. Choose one primary lens and up to two structurally different alternatives only when variants are requested.
2. Load the matching template from `prompt_templates.json`.
3. Fill every template variable using `prompt_variable_schema.json`:
   - use the first available listed source;
   - infer only when `infer_if_missing` is true;
   - apply the configured default when present;
   - remove optional clauses cleanly when their value is absent;
   - never leave `{{...}}` or section markers in the final prompt.
4. Map every critical commitment into the prompt or into an explicit post-processing requirement.
5. For scene graphs, generate route-specific prompts rather than one overloaded prompt:
   - one global prompt for `direct_generation` or the coherent base image;
   - separate prompts for background, hero subjects, interacting groups, supporting layers, and effects when compositing;
   - no generative prompt for deterministic assets that must be exact.
6. Validate with `ban_registry.json`:
   - revise hard failures before proceeding;
   - replace vague warnings when a more observable description is available;
   - allow model-specific technical terms listed in `allowed_model_terms`.
7. Format model parameters for the chosen interface. Verify versioned parameters against current official documentation when possible; otherwise omit uncertain parameters rather than guessing.

### Prompt gate

Proceed only when:

- no unresolved template markers remain;
- every critical commitment is represented;
- no hard ban-registry rule fails;
- model-specific syntax matches the verified access route;
- inferred details do not contradict the user or brief.

## Stage 4B: Generate or Hand Off

When the user asked to generate or edit an image:

- Execute the selected production route; do not silently fall back to a one-pass generation for a high-risk scene.
- For direct routes, use the available image-generation or image-editing tool with the optimized prompt.
- For candidate-and-repair, preserve the strongest global candidate and use tight masks for failed regions.
- For structure-guided work, use available pose, depth, segmentation, sketch, reference, or regional controls; otherwise provide the required control artifact plan instead of pretending the constraint was enforced.
- For layered work, generate semantic chunks and composite only after checking perspective, scale, lighting, and occlusion compatibility.
- For hybrid work, keep exact text, logos, data, UI, and technical geometry outside generative pixels and assemble them with suitable deterministic tools.
- Include all referenced images through the tool's supported attachment mechanism.
- Do not claim that an external model was used unless that exact model was actually called.
- If generation is unavailable or the selected model is manual-only, provide a clean copy-paste prompt and concise interface settings.

When the user asked only for a brief, model comparison, or prompt, stop at the requested deliverable.

## Stage 5: Visual Review

Review only images that are actually visible to the runtime.

### Pass 1: Commitment review

For each C-ID, record:

- `pass`: present and correct;
- `minor_issue`: present but imperfect;
- `critical_failure`: missing or wrong and marked critical;
- `uncertain`: not observable at the available resolution or crop.

For text, separately assess presence, spelling, and legibility.

### Pass 2: Complex-scene quality gates

When a scene graph or controlled route exists, evaluate the gates from `complex_scene_strategy.json` in this order:

1. **Semantic:** entities, counts, attributes, spatial relations, actions, and interactions.
2. **Structural:** anatomy, object continuity, perspective, and occlusion order.
3. **Physical:** contact, weight, reflections, shadows, and material behavior.
4. **Symbolic:** exact text, logo geometry, data, UI, and diagram labels.
5. **Integration:** scale, lighting direction, color grade, edges, grain, depth of field, and contact shadows across layers.
6. **Continuity:** identity, wardrobe, product shape, style, and protected regions.

Use the scene graph's QA questions as verifiable tests. Mark a gate `uncertain` when the available crop or resolution cannot support a judgment.

### Pass 3: Holistic review

Assess requirement alignment, composition, mood, color, brand consistency, visual hierarchy, artifacts, edge quality, and delivery suitability. Separate observable defects from subjective preferences.

### Verdict

- No critical failures: approve and list optional refinements.
- One or two critical failures: provide targeted changes tied to C-IDs and an updated prompt.
- Three or more critical failures: reconsider the prompt, model, scene graph, or production route; state which capability or integration gap caused the recommendation.
- Any blocking uncertainty: request a higher-resolution or uncropped image instead of approving.

Repair at the smallest reliable scope: local mask, semantic chunk, layer, prompt, model, then brief. Do not restart the whole pipeline when a narrower repair preserves successful work.

## Stage 6: Post-Processing

Load `post_processing_mappings.json` only when post-processing is needed.

- Choose operations based on visible defects and delivery requirements.
- Use the configured dependencies and ordering as defaults, but adjust order when an operation would destroy information needed by a later step.
- Execute supported operations when tools and file access are available.
- For unsupported operations, provide exact tool, setting, and expected-result guidance.
- Re-review the processed output before export.

## Stage 7: Export and Checkpoints

Load the target platform from `export_mappings.json`. Produce only useful variants; do not automatically create every possible size.

Use `{project}_{variant}_{dimensions}.{format}` and provide a delivery manifest when multiple files exist.

For Director-mode work that spans multiple turns, save checkpoints when file access is available and persistence is useful:

```text
artifacts/<project-slug>/
  design-brief.json
  risk-profile.json
  scene-graph.json
  production-plan.md
  prompts.md
  review.md
  manifest.json
```

Update the brief first when requirements change. Do not treat a chat summary alone as persistent state.

## Core Rules

1. Match workflow depth to the request; never force a simple image through the full pipeline.
2. Keep requirements, model choice, and prompt strategy as separate decisions.
3. Ask less and infer carefully, but label assumptions that materially affect the output.
4. Treat commitments as the review contract.
5. Select production strategy before selecting the model; model choice alone does not solve compositional complexity.
6. Fragment by semantic layers and interacting groups, not by every object.
7. Treat model ratings as dated guidance, not timeless facts.
8. Prefer executable delivery over prompt-only advice when the user asked for an image and a generation tool is available.
9. Never fabricate tool access, enforced controls, model access, image observations, sources, or successful exports.
