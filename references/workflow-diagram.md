# AI Design Director Workflow

```mermaid
flowchart TB
    A["User request or supplied image"] --> B["Extract requirements"]
    B --> C["Score compositional risks and apply hard overrides"]
    C --> D{"Production route"}

    D -->|"Direct"| Q1["Compact brief and candidate set"]
    D -->|"Candidate + repair"| Q2["Generate coherent candidates, select, mask local defects"]
    D -->|"Structure guided"| S1["Create scene graph and layout, pose, depth, segmentation, sketch, or regional controls"]
    D -->|"Layered semantic composite"| L1["Create scene graph and semantic layer plan"]
    D -->|"Hybrid asset pipeline"| H1["Create scene graph and separate deterministic assets"]

    L1 --> L2["Background plate"]
    L2 --> L3["Hero subjects and small interacting groups"]
    L3 --> L4["Supporting depth layers and effects"]
    L4 --> L5["Composite and unify perspective, light, shadows, color, grain, and depth of field"]

    H1 --> H2["Generate flexible visual material"]
    H1 --> H3["Build exact text, logos, data, UI, geometry, or technical structure in deterministic tools"]
    H2 --> H4["Assemble"]
    H3 --> H4

    Q1 --> M["Select feasible model and tools"]
    Q2 --> M
    S1 --> M
    M --> P["Generate route-specific prompts and execute"]
    P --> R["Commitment review"]
    L5 --> R
    H4 --> R

    R --> G1["Semantic gate"]
    G1 --> G2["Structural gate"]
    G2 --> G3["Physical gate"]
    G3 --> G4["Symbolic gate"]
    G4 --> G5["Integration gate"]
    G5 --> G6["Continuity gate"]
    G6 --> V{"Verdict"}

    V -->|"Pass"| E["Post-process and export"]
    V -->|"Local failure"| F1["Repair mask or semantic chunk"]
    V -->|"Route failure"| F2["Revise scene graph, model, or production route"]
    F1 --> R
    F2 --> C
```

Select the production strategy before selecting a model. Complex scenes fail through composition, control, and integration gaps that model choice alone cannot solve.
