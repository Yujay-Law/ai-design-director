# AI Design Director — Workflow Diagram (Revised Architecture)

```mermaid
flowchart TB
    subgraph INIT["Stage 0: Context Loading & Runtime Detection"]
        A([User Request]) --> B["0a. Load Configurations<br/>models, capabilities, weights,<br/>templates, ban registry, lenses"]
        B --> C["0b. Detect Runtime Mode<br/>API-accessible vs Manual-only<br/>for each model"]
        C --> D["0c. Check Memory / Context<br/>extract existing user info<br/>avoid re-asking"]
    end

    subgraph STAGE1["Stage 1: Requirement Discovery"]
        D --> E{"Enough context?"}
        E -->|"No"| F["Activate Modules via Triggers<br/>(interview_modules.json)"]
        F --> G["Dynamic Interview:<br/>Max 3 critical Qs per round<br/>Skip if default/skip_if applies"]
        G --> H{"GATE 1: Confidence ≥ 0.85<br/>All critical modules<br/>covered?"}
        H -->|"No — continue"| F
        H -->|"Yes"| I["Consolidate Discovery Data"]
        E -->|"Yes"| I
    end

    subgraph STAGE2["Stage 2: Design Brief w/ Commitments"]
        I --> J["Load Brief Template<br/>(design_brief_templates.json)"]
        J --> K["Generate Commitment List<br/>C1, C2... CN with types,<br/>priorities, verifiable descriptions"]
        K --> L["Select Creative Lenses<br/>Primary + 2 alternatives<br/>(creative_lenses.json)"]
        L --> M["Populate All Brief Sections<br/>from Discovery + Commitments<br/>+ Lens Selection"]
        M --> N["GATE 2: 9 Validations<br/>All critical commitments have<br/>verifiable descriptions"]
        N -->|"Fail — revise"| M
        N -->|"Pass"| O([Design Brief Artifact<br/>w/ Commitment IDs])
    end

    subgraph STAGE3["Stage 3: Model Recommendation"]
        O --> P["Extract Project Weights<br/>(project_type_weights.json)"]
        P --> Q["Score All Active Models:<br/>Σ (capability_rating ×<br/>default_weight × project_multiplier)"]
        Q --> R["Apply Hard Constraints:<br/>Format mismatch, access limitation,<br/>fatal capability gap"]
        R --> S["GATE 3: Model Feasibility<br/>Supports format? No fatal<br/>limitation vs commitments?"]
        S -->|"Fail — adjust"| R
        S -->|"Pass"| T{"User specified<br/>a model?"}
        T -->|"Yes — validate"| U["Validate User Choice<br/>Flag if suboptimal<br/>with reasoning"]
        T -->|"No — recommend"| V["Present Top 3<br/>with Scores + Reasoning<br/>+ Access Method"]
        U --> W([Model Decision<br/>+ Runtime Mode])
        V --> W
    end

    subgraph STAGE4["Stage 4: Prompt Generation"]
        W --> X["For Each Target Model:<br/>Load Template + Apply<br/>Creative Lens Override"]
        X --> Y["Fill Template Variables<br/>from Design Brief<br/>including Commitment C-IDs"]
        Y --> Z["Validate Against<br/>Ban Registry<br/>(ban_registry.json)"]
        Z --> ZA{"GATE 4: Prompt Quality<br/>No R2/R4 blocks?<br/>Flags surfaced?"}
        ZA -->|"Fail — revise"| Y
        ZA -->|"Pass"| ZB["Format for Runtime Mode<br/>API params or<br/>Copy-paste instructions"]
        ZB --> ZC([Optimized Prompts<br/>per Model + Lens])
    end

    subgraph STAGE5["Stage 5: Quality Review — Two-Pass"]
        ZC --> ZD[("User Generates<br/>Images with Model")]
        ZD --> ZE["Pass 1: Component-Level<br/>Check each C-ID individually:<br/>Present? Correct? Legible?"]
        ZE --> ZF["Pass 2: Holistic Evaluation<br/>Composition, Mood, Color,<br/>Brand, Balance, Technical"]
        ZF --> ZG["Generate Verdict:<br/>Critical failures from<br/>both passes"]
        ZG --> ZH{"GATE 5: Quality<br/>Threshold"}
        ZH -->|"0 critical: Approve"| ZI["Note Optional<br/>Minor Improvements"]
        ZH -->|"1-2 critical: Revise"| ZJ["Targeted Feedback<br/>per C-ID:<br/>Exact prompt changes"]
        ZH -->|"3+ critical: Rethink"| ZK["Recommend:<br/>Model Switch or<br/>Major Prompt/Brief Revision"]
        ZJ --> ZD
        ZK --> ZD
        ZI --> ZL["Approved for Delivery"]
    end

    subgraph STAGE6["Stage 6: Post-Processing"]
        ZL --> ZM["Check Post-Processing<br/>Needs from Discovery"]
        ZM --> ZN{"Post-processing<br/>needed?"}
        ZN -->|"No"| ZO([Ready for Export])
        ZN -->|"Yes"| ZP["Map Operations to Tools<br/>(post_processing_mappings.json)"]
        ZP --> ZQ["Execute in Order:<br/>1. Upscaling<br/>2. Background Removal / Transparency<br/>3. Color Correction<br/>4. Cropping / Resizing<br/>5. Vectorization<br/>6. SVG Optimization<br/>7. Format Conversion<br/>8. Compression<br/>9. Metadata Embedding"]
        ZQ --> ZR["Verify Post-Processed<br/>Output Quality"]
        ZR --> ZO
    end

    subgraph STAGE7["Stage 7: Final Export"]
        ZO --> ZS["Look Up Export Mapping<br/>for Platform<br/>(export_mappings.json)"]
        ZS --> ZT["Determine Format, DPI,<br/>Color Space, Compression,<br/>Variants"]
        ZT --> ZU["Generate All Variants<br/>@2x, @3x, _print, _dark, etc."]
        ZU --> ZV["Apply Naming Convention:<br/>{project}_{variant}_{dims}.{format}"]
        ZV --> ZW["Generate Delivery Manifest<br/>Table of all files + specs"]
        ZW --> ZX([Final Deliverables])
    end

    subgraph FEEDBACK["Feedback Loops"]
        ZX --> ZY["Optionally Save as<br/>Checkpoint Artifact<br/>for Future Sessions"]
        ZJ --> ZZ["Update Design Brief<br/>Risk Assessment<br/>with Lessons Learned"]
        ZZ --> O
        ZK --> W
    end

    style INIT fill:#1a1a2e,stroke:#e94560,color:#fff
    style STAGE1 fill:#16213e,stroke:#0f3460,color:#fff
    style STAGE2 fill:#16213e,stroke:#533483,color:#fff
    style STAGE3 fill:#16213e,stroke:#f5a623,color:#fff
    style STAGE4 fill:#16213e,stroke:#e94560,color:#fff
    style STAGE5 fill:#16213e,stroke:#4ecca3,color:#fff
    style STAGE6 fill:#16213e,stroke:#00adb5,color:#fff
    style STAGE7 fill:#16213e,stroke:#eeeeee,color:#fff
    style FEEDBACK fill:#1a1a2e,stroke:#f5a623,color:#fff
    style O fill:#533483,stroke:#e94560,color:#fff,stroke-width:3px
    style W fill:#f5a623,stroke:#fff,color:#fff
    style ZC fill:#e94560,stroke:#fff,color:#fff
    style ZX fill:#4ecca3,stroke:#fff,color:#fff
```

## Key Changes from Initial Architecture

| Change | Rationale |
|--------|-----------|
| **Stage 0 added** | Runtime mode detection and context loading before any user interaction |
| **Stages 3 & 4 swapped** | Model recommendation before prompt generation — you need to know the model to write the right prompt structure |
| **Commitment IDs (C1...CN)** | SCOPE-inspired traceability — each required element has a unique ID mapped through quality review |
| **Creative Lenses** | UPG-inspired structural diversity — lens rotation prevents prompt monoculture |
| **Ban Registry validation** | UPG-inspired quality enforcement — blocking hard fails (abstract nouns as subjects, lazy endings), flagging warnings (clichés, weak adjectives) |
| **Two-pass quality review** | Volkswagen/AWS-inspired split evaluation — component-level per commitment + holistic overall |
| **Explicit validation gates** | Between every stage (5 gates total) with clear pass/fail criteria and revision loops |
| **Runtime mode awareness** | BananaHub-inspired — adapting deliverables to API vs. manual model access |
| **Project type weights** | Configuration-driven scoring — multipliers from `project_type_weights.json` adjust capability importance per project type |
| **Checkpoint artifacts** | img-gen-mcp-inspired persistence — each stage offers to save its output for cross-session reference |

## Validation Gates

| Gate | Stage Boundary | What It Checks |
|------|---------------|----------------|
| **Gate 1** | Stage 1 → 2 | Confidence ≥ 0.85, all critical modules covered |
| **Gate 2** | Stage 2 → 3 | 9 brief validations, all commitments verifiable |
| **Gate 3** | Stage 3 → 4 | Model supports format, no fatal limitation vs. commitments |
| **Gate 4** | Stage 4 → 5 | No R2/R4 ban registry blocks, all flags surfaced |
| **Gate 5** | Stage 5 → 6 | Quality threshold: 0/1-2/3+ critical failures → approve/revise/rethink |

## Feedback Loops

1. **Quality Review → Prompt Revision**: 1-2 critical failures → targeted prompt changes → regenerate
2. **Quality Review → Model Switch**: 3+ critical failures → re-evaluate model choice → new prompt
3. **Quality Review → Brief Update**: Recurring pattern of failure → update Design Brief risk assessment
4. **Export → Checkpoint**: Final deliverables → optionally save as persistent artifact
