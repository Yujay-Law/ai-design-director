# AI Design Director — Architecture & Extension Guide (Revised)

## Overview

The AI Design Director is a configuration-driven skill for orchestrating AI image generation workflows. Every major decision point is backed by configuration files so that adding a new model, format, or workflow stage requires primarily data changes rather than rewriting the skill instructions.

The architecture draws on proven patterns from production AI pipelines (SCOPE, UPG, Volkswagen/AWS, img-gen-mcp, BananaHub) while remaining fully self-contained as a portable skill. Key innovations include commitment-ID traceability through the entire pipeline, creative lens rotation for prompt diversity, a ban registry for quality enforcement, and two-pass quality review.

## Architecture Principles

### 1. Configuration-Driven Design

All business rules live in JSON configuration files under `config/`. The skill body (SKILL.md) contains the orchestration logic — the "how to think" — while configurations contain the "what is true." This separation means:

- Adding a new model: add entries to `models.json`, `model_capabilities.json`, and `prompt_templates.json`
- Adding a new export format: add to `export_mappings.json`
- Adding a new interview question: add to `interview_modules.json`
- Changing model scoring priorities: adjust `project_type_weights.json`

### 2. Design Brief as Central Artifact with Commitment Tracking

The Design Brief (Stage 2) is the single source of truth for the entire workflow. Every required element gets a unique commitment ID (C1, C2... CN) that remains traceable through prompt generation and quality review. When an image fails review, feedback maps to specific commitment IDs rather than vague impressions.

### 3. Model Agnosticism with Runtime Awareness

No model-specific logic is hardcoded. The skill discovers model capabilities from configuration files and adapts its behavior accordingly. Stage 0 detects which models are API-accessible vs. manual-only, and deliverables are formatted accordingly.

### 4. Validation Gates Between Every Stage

Inspired by UPG's validation layers, explicit gates block progression when quality checks fail. Each gate has clear pass/fail criteria and defined revision paths. This prevents flawed artifacts from propagating downstream.

### 5. Router → Worker → Validator Pattern

The skill follows the recommended skill chaining architecture: discovery routes to the appropriate modules, each stage performs bounded work, and validation gates enforce quality before handoff.

## Directory Structure

```
ai-design-director/
├── SKILL.md                          # Main skill instructions (the skill body, 259 lines)
├── config/                           # All configuration files (10 files)
│   ├── models.json                   # Model registry (7 models)
│   ├── model_capabilities.json       # 15-capability rating matrix (0-10 scores)
│   ├── project_type_weights.json     # Weight multipliers per project goal [NEW]
│   ├── prompt_templates.json         # Model-specific prompt templates by style category
│   ├── ban_registry.json             # Banned words, clichés, weak patterns [NEW]
│   ├── creative_lenses.json          # 6 structural approaches for prompt diversity [NEW]
│   ├── interview_modules.json        # 8 discovery modules with dynamic triggers
│   ├── design_brief_templates.json   # 13-section brief with commitment-ID schema
│   ├── export_mappings.json          # 11 platform → format/DPI/color space mappings
│   └── post_processing_mappings.json # 9 post-processing operations + tool recommendations
├── references/                       # Documentation loaded as needed
│   ├── workflow-diagram.md           # Mermaid diagram of the full 7-stage process
│   ├── ARCHITECTURE.md               # This file
│   └── RESEARCH_SUMMARY.md           # Research findings and design rationale [NEW]
├── scripts/                          # Executable helpers (future)
│   └── (empty — add scoring scripts, format converters, etc.)
└── assets/                           # Static assets (future)
    └── (empty — add brand templates, color palettes, etc.)
```

## Data Flow (Revised)

```
Stage 0: Context Loading
    ├─ Load configs
    ├─ Detect runtime mode (API vs. manual)
    └─ Check memory for existing user info
         │
Stage 1: Dynamic Discovery
    ├─ Activate interview modules via triggers
    ├─ Ask max 3 Q per round, adapt based on answers
    └─ [GATE 1: confidence ≥ 0.85]
         │
Stage 2: Design Brief w/ Commitments ←── design_brief_templates.json
    ├─ Generate commitment list (C1...CN with types, priorities)
    ├─ Select creative lenses (primary + 2 alt from creative_lenses.json)
    ├─ Populate all 13 sections
    └─ [GATE 2: 9 validations, all commitments verifiable]
         │
         ├─────────────────────────────────────┐
         ▼                                     │
Stage 3: Model Recommendation                  │
    ├─ Apply project_type_weights.json         │
    ├─ Score all active models                 │
    ├─ Apply hard constraints                  │
    └─ [GATE 3: feasibility check]             │
         │                                     │
Stage 4: Prompt Generation ←── Design Brief ───┤
    ├─ Load model templates + creative lens     │
    ├─ Fill template variables                  │
    ├─ Validate against ban_registry.json       │
    └─ [GATE 4: prompt quality]                │
         │                                     │
Stage 5: Quality Review ←── Design Brief ──────┘
    ├─ Pass 1: Component-level (per C-ID)
    ├─ Pass 2: Holistic evaluation
    └─ [GATE 5: quality threshold]
         │
Stage 6: Post-Processing ←── post_processing_mappings.json
         │
Stage 7: Final Export ←── export_mappings.json
         │
    Final Deliverables
```

## Commitment Tracking System

The commitment tracking system (inspired by SCOPE's semantic commitments) is the architectural backbone of quality review. Here's how it works:

1. **Stage 2** generates a numbered commitment list from discovery data. Each commitment has:
   - A unique ID (C1, C2, C3...)
   - A type (subject, text, supporting_element, character, brand_element)
   - A verifiable description
   - A priority (critical or nice_to_have)

2. **Stage 4** ensures every critical commitment is addressed in the generated prompts. If a commitment can't be expressed in a prompt (e.g., "must be vector"), it becomes a post-processing requirement instead.

3. **Stage 5 Pass 1** evaluates each commitment individually: present? correct? legible? Failures are reported with the specific C-ID.

4. **Stage 5 feedback** references commitment IDs: "C3 (water splashes around the shoe): Present but too subtle. Add 'prominent water splashes with visible individual droplets frozen in mid-air' to the prompt."

## Scoring Algorithm (Model Recommendation)

```
For each active model:
  score = 0
  For each capability in model_capabilities.json:
    project_multiplier = project_type_weights[project_goal][capability] ?? 1.0
    effective_weight = capability.weight_default × project_multiplier
    score += model_ratings[model][capability] × effective_weight

Models are ranked by score descending.
Hard constraints are then applied (format mismatch, access limitation, fatal capability gap).
```

The project_type_weights.json file is the single place to adjust scoring priorities. Each project goal maps to capability weight multipliers — values >1.0 increase importance, values <1.0 decrease it. This replaces the previous approach of deriving weights from heuristics.

## Extension Points

### Extension Point 1: Adding a New Image Model

**Files to modify:** `models.json`, `model_capabilities.json`, `prompt_templates.json`

That's it. The recommendation engine, prompt generator, ban registry validation, creative lenses, and export stage all consume configuration generically.

### Extension Point 2: Adding a New Capability

**File to modify:** `model_capabilities.json` (add capability + rate every model), `project_type_weights.json` (add multiplier for each project goal)

### Extension Point 3: Adding a New Prompt Style Category

**File to modify:** `prompt_templates.json` (add under desired model's categories)

### Extension Point 4: Adding a New Interview Module

**File to modify:** `interview_modules.json` (add module + update stage_triggers)

### Extension Point 5: Adding a New Delivery Platform

**Files to modify:** `export_mappings.json` (add mapping), `interview_modules.json` (add platform to options list)

### Extension Point 6: Adding a New Post-Processing Operation

**Files to modify:** `post_processing_mappings.json` (add operation), `interview_modules.json` (add to post-processing question options)

### Extension Point 7: Adding a New Creative Lens

**File to modify:** `creative_lenses.json` (add lens entry with vocabulary, composition strategy, model compatibility)

### Extension Point 8: Adding a New Ban Registry Rule

**File to modify:** `ban_registry.json` (add to relevant category or create new category)

### Extension Point 9: Adding a New Workflow Stage

**Files to modify:** `SKILL.md` (add stage section with gate), `workflow-diagram.md` (update Mermaid)

## Quality Review Thresholds

| Critical Failures | Action |
|-------------------|--------|
| 0 | Approve for delivery. Note optional minor improvements. |
| 1-2 | Flag for targeted revision. Provide exact prompt changes per C-ID and holistic criterion. |
| 3+ | Recommend model switch, major prompt revision, or brief reconsideration. Explain which capability gap or commitment mismatch caused the failure. |

## Future Compatibility Considerations

1. **New model types** (video, 3D): Extend the "type" field in models.json.
2. **Multi-model pipelines**: Architecture supports generating prompts for multiple models simultaneously. Future: chain models (Midjourney concept → Recraft vectorization).
3. **A/B prompt testing**: Creative lenses already provide structurally different variants. Extend with controlled A/B comparisons in quality review.
4. **Automated generation**: If an MCP for image generation becomes available, integrate via a "generate" step keyed to model configuration.
5. **Team collaboration**: Design Brief and commitment lists are designed to be shareable artifacts.
6. **Brand-specific evaluators**: The quality review structure (component-level + holistic) mirrors Volkswagen/AWS's approach. Future: brand-specific evaluation criteria in the Design Brief.
7. **Drift monitoring**: When multiple generations span days, the commitment system enables drift detection — "C2 was correct in gen 1 but wrong in gen 3."
