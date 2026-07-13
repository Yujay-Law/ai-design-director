# Research Summary, Architecture Critique & Improvement Plan

> Implementation note (2026-07-13): The v2 skill now includes Quick/Director/Review modes, a pre-model Design Brief, compositional risk scoring, scene graphs, five production routes, semantic fragmentation, post-model lens selection, a prompt-variable contract, model freshness metadata, executable cross-file and routing validation, real generation handoff, observable-only multi-gate review, targeted repair, and persistent checkpoint guidance. The improvement sections below are retained as design history.

## 1. Research Methodology

The research phase examined 15+ open-source projects, academic papers, and production systems spanning six categories:

- AI image generation workflow orchestrators (SCOPE, Lixpi, BananaHub Skill, img-gen-mcp)
- Prompt engineering frameworks (UPG, Open Prompts)
- Model routing and recommendation engines (DiffusionAgent, NVIDIA LLM Router, DAK-UCB)
- Quality review and evaluation pipelines (Volkswagen/AWS, DEPT Agency, T2I-CompBench)
- AI-assisted design tools (AiDesigner)
- Skill design best practices (Anthropic Skill Creator, skill-creator-plus)

## 2. Key Design Patterns Discovered

### Pattern 1: Persistent Semantic Commitments (SCOPE)

**What it is:** SCOPE treats prompt requirements as persistent, uniquely-ID'd "semantic commitments" (entities, constraints, unknowns) that remain traceable across decompose → generate → verify → repair stages. When verification fails, failures map back to specific commitment IDs for targeted repair rather than blind regeneration.

**Why it is useful:** This eliminates the "Conceptual Rift" — where requirements lose their identity across stages. It enables surgical fixes instead of full re-generation, saving cost and iteration time. The Design Brief in our architecture plays a parallel role, but currently lacks the commitment-ID traceability that would let us say "commitment #3 (blue background) failed verification" rather than "the image looks wrong."

**Adoption plan:** Add commitment IDs to the Design Brief's required_elements section. Each element gets a short ID. The quality review stage maps issues back to specific commitment IDs, enabling targeted prompt revision instead of full prompt rewrites.

### Pattern 2: Validation Gates Between Pipeline Stages (UPG)

**What it is:** UPG implements explicit validation layers (L1–L9.2) at every phase boundary, with hard checks that gate progression. A prompt cannot reach Phase 6 unless it passes Phase 5's validation. The Ban Registry enforces quality by blocking known weak adjectives and patterns.

**Why it is useful:** Validation gates prevent garbage from propagating downstream. In our architecture, a flawed Design Brief could produce bad prompts, which waste generation attempts. Gates create hard stops where quality is verified before resources are spent.

**Adoption plan:** Add explicit validation gates with pass/fail criteria between every stage. The Design Brief template already has `post_brief_validation` checks — this pattern should extend to prompt generation (validate prompt against model constraints before presenting) and to quality review (already present).

### Pattern 3: Workflow Persistence & Step Lifecycle (img-gen-mcp)

**What it is:** img-gen-mcp persists workflow state to disk (`.image-mcp-workflows.json`) with explicit step open/close semantics. Workflows survive restarts and can be resumed. Each step is a discrete, tracked unit.

**Why it is useful:** Real image generation workflows span hours or days (generate, review, iterate). Without persistence, context is lost. The step lifecycle pattern (create → execute → close → next) creates audit trails and enables interruption recovery.

**Adoption plan:** The skill should save the Design Brief, generated prompts, model recommendations, and quality reviews as artifacts the user can reference across sessions. While the skill itself doesn't run a server, it should produce persistent checkpoint files.

### Pattern 4: Component-Level + Holistic Evaluation (Volkswagen/AWS)

**What it is:** Volkswagen's pipeline splits quality evaluation into two tiers: component-level technical checks (Florence-2 segmentation + Claude per-component scoring) and brand-guideline compliance (Claude with brand guidelines as context). They also fine-tune a brand-specific evaluator model.

**Why it is useful:** This two-tier split produces more actionable feedback than a single holistic score. "The grille is wrong" is more useful than "the car looks off." It also enables parallel evaluation of different aspects.

**Adoption plan:** Split quality review into component-level checks (are specific required elements present and correct?) and holistic checks (composition, mood, brand consistency). Each required element from the Design Brief gets evaluated individually.

### Pattern 5: Creative Lenses (UPG)

**What it is:** UPG defines 8 Creative Lenses (PHOTO, CINE, TEXTURAL, PAINT, ENV, SYMBOLIC, MINIMAL, SENSORY) that generate structurally different prompts even for the same theme. Each lens has compatibility rules with aspect ratios and subject types.

**Why it is useful:** This prevents prompt monoculture — generating 5 similar prompts that only differ in adjectives. Lenses enforce genuine creative diversity by changing the prompt's structural approach, not just its word choice.

**Adoption plan:** When the user wants multiple prompt variants, apply creative lens rotation rather than adjective swapping. Define 4-6 lenses appropriate for a design director (e.g., BOLD_GRAPHIC, PHOTOGRAPHIC, MINIMAL_CLEAN, ILLUSTRATIVE, CONCEPTUAL, EDITORIAL).

### Pattern 6: Runtime Mode Detection (BananaHub Skill)

**What it is:** BananaHub detects three runtime modes: provider-backed (API available), host-native (agent tools can generate), and prompt-only (user must paste the prompt). It adapts its behavior accordingly — providing API calls when possible, optimized pasteable prompts when not.

**Why it is useful:** Not every model is accessible in every environment. Midjourney has no API, so you can't auto-generate. Recognizing this and adapting the deliverable (a pasteable Discord prompt vs. an API call) avoids frustration.

**Adoption plan:** In the model recommendation and prompt generation stages, detect whether the recommended model is API-accessible or requires manual use. Adapt the deliverable format accordingly (API parameters vs. copy-paste instructions).

### Pattern 7: Router → Worker → Validator Chaining (Skill Design Best Practices)

**What it is:** Skills should follow a three-role architecture: Router detects intent and delegates, Worker performs the bounded task, Validator enforces quality before handoff. Each role is independently testable.

**Why it is useful:** Clean separation of concerns. The Router can be swapped (different trigger conditions) without changing Workers. Validators can be independently hardened.

**Adoption plan:** The skill already follows this pattern implicitly (discovery routes to brief, brief routes to prompts, quality review validates). Make it explicit in the skill description so future maintainers understand the intent.

## 3. Limitations of Existing Projects

| Project | Key Limitation | How We Improve |
|---------|---------------|----------------|
| **SCOPE** | Requires detection models (YOLO, CLIP) — not usable in a skill without MCP tools. Academic prototype, not production-hardened. | Use LLM-based visual evaluation instead of CV models. Design for skill-based execution, not Python pipeline. |
| **UPG** | 30KB system prompt — too complex for reliable LLM execution. No design discovery phase. Focused only on prompt generation, not full workflow. | 282-line skill body with config externalization. Full 7-stage pipeline from discovery to export. |
| **BananaHub Skill** | Model-specific (Gemini, Nano Banana). No design brief. No quality review or export stage. | True model agnosticism via configuration. Complete pipeline coverage. |
| **img-gen-mcp** | Requires running a server. Step tracking is operational, not design-oriented. No discovery or creative direction. | Portable skill format. Design-oriented workflow with creative judgment. |
| **Open Prompts** | Web application, not a skill. Template gallery without orchestration. | Orchestration-first design. Templates are a component, not the product. |
| **DiffusionAgent** | Model routing only. No prompt generation, no quality review, no export. | Full pipeline. Model routing is one stage among seven. |
| **Volkswagen Pipeline** | Proprietary, AWS-specific. Requires Florence-2 and fine-tuned evaluators. | Portable, no external model dependencies beyond the LLM executing the skill. |
| **AiDesigner** | CLI-only, code-generation focused. No image model recommendation, no export stage. | Skill format, image-generation focused, complete pipeline. |

**Common weakness across all projects:** No existing project handles the complete pipeline from creative discovery through final export. Each excels at one or two stages but leaves gaps. The AI Design Director is the only architecture that treats the Design Brief as the central artifact connecting all stages.

## 4. Architectural Improvements to Implement

Based on the research, the following improvements should be made to the AI Design Director before finalizing:

### Improvement 1: Commitment Tracking in the Design Brief

**Current state:** The Design Brief has a `required_elements` section with free-text descriptions.

**Improvement:** Add unique commitment IDs to each required element. During quality review, evaluate each commitment individually and map failures to specific IDs. This enables targeted prompt refinement.

**Schema change in `design_brief_templates.json`:**

```json
"required_elements": {
  "commitments": [
    {
      "id": "C1",
      "type": "subject",
      "description": "A red running shoe as the main focal point",
      "priority": "critical"
    },
    {
      "id": "C2", 
      "type": "text",
      "description": "The headline 'UNSTOPPABLE' in bold sans-serif",
      "priority": "critical"
    }
  ]
}
```

### Improvement 2: Ban Registry for Prompt Quality

**Current state:** Prompt templates have no quality enforcement.

**Improvement:** Add a `ban_registry.json` config file listing overused words, cliche patterns, and weak modifiers that should never appear in production prompts. The prompt generation stage validates against this registry before presenting prompts.

### Improvement 3: Creative Lenses for Prompt Diversification

**Current state:** When multiple prompt variants are requested, the skill would generate structurally similar prompts.

**Improvement:** Add a `creative_lenses.json` config defining 5-6 structural approaches to prompt construction. When the user wants multiple prompt variants for the same subject, rotate through lenses rather than swapping adjectives.

### Improvement 4: Runtime Mode Awareness

**Current state:** The skill recommends models without considering whether the user can actually access them.

**Improvement:** Before recommending a model, check: does it have an API? If not, note that the user will need to use the model's native interface (Discord for Midjourney, web app for others). Adapt the prompt format accordingly (API parameters vs. copy-paste text).

### Improvement 5: Explicit Validation Gates

**Current state:** Stages flow into each other with implicit quality checks.

**Improvement:** Add explicit gate criteria between each stage. A gate is a checklist that must pass before the next stage begins. If a gate fails, the skill loops back to the appropriate earlier stage with specific revision guidance.

### Improvement 6: Split Quality Review into Component + Holistic Tiers

**Current state:** Quality review evaluates all criteria together in a flat list.

**Improvement:** Split into two sequential passes:
- **Pass 1 (Component-level):** Check each required element commitment individually. Is it present? Is it correct?
- **Pass 2 (Holistic):** Evaluate composition, mood, brand consistency, overall visual quality.

This produces more actionable feedback and mirrors the Volkswagen/AWS production pattern.

### Improvement 7: Checkpoint Artifacts

**Current state:** The skill produces artifacts implicitly but doesn't save them.

**Improvement:** Add explicit checkpoint guidance — after each stage, offer to save the output (Design Brief, generated prompts, quality review) as a persistent artifact the user can reference in future sessions.

## 5. Revised Architecture Proposal

Incorporating all improvements, the revised architecture is:

```
                    ┌─────────────────────────────────┐
                    │     Configuration Layer          │
                    │  models.json                     │
                    │  model_capabilities.json         │
                    │  prompt_templates.json           │
                    │  interview_modules.json          │
                    │  design_brief_templates.json     │
                    │  export_mappings.json            │
                    │  post_processing_mappings.json   │
                    │  ban_registry.json         [NEW] │
                    │  creative_lenses.json      [NEW] │
                    │  project_type_weights.json [NEW] │
                    └───────────────┬─────────────────┘
                                    │ reads
    ┌───────────────────────────────▼──────────────────────────────┐
    │                    Orchestration Layer (SKILL.md)            │
    │                                                              │
    │  Stage 0: Context Loading                                    │
    │    └─ Load configs + check memory for existing user info     │
    │                                                              │
    │  Stage 1: Dynamic Discovery          [GATE: confidence≥0.85] │
    │    └─ Adaptive interview, module triggers, max 3 Q/round     │
    │                                                              │
    │  Stage 2: Design Brief w/ Commitments [GATE: 7 validations]  │
    │    └─ Structured brief, commitment IDs, checkpoint artifact  │
    │                                                              │
    │  Stage 3: Model Recommendation       [GATE: constraints OK]  │
    │    └─ Weighted scoring, runtime mode detection, ranking      │
    │                                                              │
    │  Stage 4: Prompt Generation           [GATE: ban registry]   │
    │    └─ Model-specific templates, creative lenses, validation  │
    │                                                              │
    │  Stage 5: Quality Review         [GATE: component+holistic]  │
    │    └─ Component-level per commitment, holistic pass          │
    │                                                              │
    │  Stage 6: Post-Processing                                   │
    │    └─ Ordered operations, tool recommendations              │
    │                                                              │
    │  Stage 7: Final Export                                      │
    │    └─ Format mapping, variants, delivery manifest           │
    └──────────────────────────────────────────────────────────────┘
```

## 6. Summary of Changes Needed

| # | Change | Files Affected | Effort |
|---|--------|---------------|--------|
| 1 | Add commitment IDs to Design Brief template | `design_brief_templates.json` | Medium |
| 2 | Create ban_registry.json | New file | Small |
| 3 | Create creative_lenses.json | New file | Small |
| 4 | Add runtime mode detection to model recommendation | `models.json`, SKILL.md Stage 4 | Small |
| 5 | Add explicit validation gates to SKILL.md | `SKILL.md` all stages | Medium |
| 6 | Split quality review into component + holistic tiers | `SKILL.md` Stage 5 | Medium |
| 7 | Add checkpoint artifact guidance | `SKILL.md` all stages | Small |
| 8 | Create project_type_weights.json for scoring priorities | New file | Small |

All changes preserve backward compatibility with the existing configuration files. The core architecture (Design Brief as central artifact, configuration-driven, model-agnostic) remains intact — these are enhancements, not redesigns.
