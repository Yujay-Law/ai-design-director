# AI Design Director

> An AI-powered design director for orchestrating complete image generation workflows — from creative discovery through prompt engineering, model recommendation, quality review, post-processing, and final export.

Built as a skill for Claude desktop app. Works with ChatGPT Images, Ideogram, Recraft, Midjourney, FLUX, and Imagen.

## Quick Start

1. Install the skill in Claude desktop app
2. Start a conversation and say something like: "Help me design a poster for our company's new product launch"
3. The skill will guide you through requirements discovery, recommend the best model, generate optimized prompts, review the output, and prepare final exports

## Architecture

This skill follows a **7-stage Router → Worker → Validator** pipeline:

```
Stage 0: Context Loading        → Load configs, detect available models
Stage 1: Requirement Discovery  → Adaptive interview, max 3 questions per round
Stage 2: Design Brief           → Central artifact with traceable commitments
Stage 3: Model Recommendation   → Weighted scoring across 15 capabilities
Stage 4: Prompt Generation      → Model-specific templates + creative lenses
Stage 5: Quality Review         → Component-level + holistic evaluation
Stage 6: Post-Processing        → Operation sequencing + tool recommendations
Stage 7: Final Export           → Platform-aware format mapping
```

## Key Design Principles

- **Configuration-driven**: adding a new model requires only config file changes — no orchestration logic edits
- **Commitment tracking**: every required element gets a unique ID (C1, C2...) traceable through the entire pipeline
- **Validation gates**: explicit quality checks at every stage boundary prevent flawed artifacts from propagating
- **Model agnostic**: no model-specific logic is hardcoded; all model knowledge lives in configuration files

## Directory Structure

```
ai-design-director/
├── SKILL.md                          # Main skill instructions
├── README.md                         # This file
├── config/                           # Configuration files (10 files)
│   ├── models.json                   # Model registry (7 models)
│   ├── model_capabilities.json       # 15-capability rating matrix (0-10)
│   ├── project_type_weights.json     # Weight multipliers per project goal
│   ├── prompt_templates.json         # Model-specific prompt templates
│   ├── ban_registry.json             # Banned words, clichés, weak patterns
│   ├── creative_lenses.json          # 6 structural approaches for diversity
│   ├── interview_modules.json        # Discovery modules with triggers
│   ├── design_brief_templates.json   # Brief structure with commitment schema
│   ├── export_mappings.json          # Platform → format/DPI mappings
│   └── post_processing_mappings.json # Operations + tool recommendations
├── references/                       # Architecture & research docs
│   ├── ARCHITECTURE.md               # Extension guide
│   ├── RESEARCH_SUMMARY.md           # Design rationale from 15+ projects
│   └── workflow-diagram.md           # Mermaid diagram
├── scripts/                          # Executable helpers (future)
└── assets/                           # Static assets (future)
```

## Supported Models

| Model | Text Rendering | Photo-Realism | Design/Layout | Vector |
|-------|---------------|---------------|---------------|--------|
| ChatGPT Images (GPT-4o) | ★★★★★ | ★★★★ | ★★★ | — |
| Ideogram | ★★★★ | ★★★★ | ★★★★ | — |
| Recraft | ★★★ | ★★ | ★★★★★ | ★★★★★ |
| FLUX | ★★ | ★★★★★ | ★★★ | — |
| Midjourney | ★ | ★★★★★ | ★★★ | — |
| Google Imagen | ★★★★ | ★★★★★ | ★★★ | — |

## Extension Guide

Adding a new model requires editing only 3 config files: `models.json`, `model_capabilities.json`, and `prompt_templates.json`. No skill logic changes needed. See [ARCHITECTURE.md](references/ARCHITECTURE.md) for the full extension guide.

## Research Foundation

This skill's architecture draws on proven patterns from 15+ open-source projects, academic papers, and production systems. Key influences:

- **SCOPE** — semantic commitment tracking with unique IDs
- **UPG** — validation gates and creative lenses
- **Volkswagen/AWS** — two-pass split quality review
- **img-gen-mcp** — workflow persistence and step lifecycle
- **BananaHub Skill** — runtime mode detection (API vs. manual)

See [RESEARCH_SUMMARY.md](references/RESEARCH_SUMMARY.md) for the full research methodology and design rationale.

## License

MIT
