# WaitGPT-Style React Rework Notes

Date: 2026-06-01

Project root: `/Users/oshanethomas/Desktop/CUBOID STUDY I/CUBOID_CH2_REDEVELOPMENT`

Source paper supplied by user: `/Users/oshanethomas/Downloads/2408.01703v1.pdf`

Generated artifact: `figures/cuboid_waitgpt_workflow_waitgpt_react.html`

Source graph data:

- `docs/cuboid_waitgpt_workflow_nodes.csv` (37 nodes)
- `docs/cuboid_waitgpt_workflow_nodes_edges.csv` (54 edges)
- `docs/cuboid_waitgpt_workflow_dimensions.csv` (40 dimension records)

## WaitGPT Cues Used

From the supplied WaitGPT paper, this rework borrows these design ideas:

- A graph of table/artifact, operation, and result primitives.
- Operation blocks that prioritize operation type and determinant parameters rather than raw code.
- Links that show input/output dependencies.
- Runtime-state glyphs that move along links.
- A toggle/replay style view for watching the diagram grow.
- A side panel for intermediate data, evidence, and node-level interrogation.
- A code/evidence panel that maps selected visual nodes back to source records.

## Adaptation For This Project

The cuboid project is not a live Pandas session, so the app does not parse or execute code. Instead, it treats the forensic audit node/edge CSVs as the diagram specification. In this adaptation:

- WaitGPT table nodes become data artifacts, trees, staged inputs, saved archives, and model-ready tables.
- WaitGPT operation nodes become inferred analysis stages such as GPA, residualization, ASR, OUwie, SURFACE, sensitivity grids, and rendering.
- WaitGPT result nodes become reports, dashboards, manuscript artifacts, figures, and synthesis records.
- Runtime glyphs represent provenance or analysis state moving through dependencies, not live dataframe rows.
- Node interrogation creates a local context package for follow-up review; it does not call an LLM or modify analysis code.

## UI Rework Applied

- Stage columns now use wider spacing and a taller row pitch so within-column arrows are visible.
- Edges are routed from left/right ports where possible, with selected-edge labels shown on click.
- Selecting a node highlights its incoming dependency arrows in blue and outgoing dependency arrows in amber, while muting unrelated edges.
- Nodes expose visible input/output ports to make dependency direction easier to follow.
- The detail panel embeds static implementation snippets for script-backed nodes. The generator selected excerpts from likely input/output, model, and rendering lines in the source scripts.
- The right detail panel was widened to make code snippets readable.
- The detail panel now collapses to a narrow side tab when no node is selected, and clicking open graph space clears the current node selection.
- Data-dimension chips can be toggled on node cards, and the detail panel now shows Tier 1 documented dimensions plus Tier 2 lightweight CSV/header/file-count dimensions.

## Current Limitations

- The source HTML depends on browser-loaded React and Babel from public CDNs; the portable zip package rewrites these to local vendored files.
- The replay order is the audit-node order, not guaranteed historical execution order.
- The diagram is manually laid out by stage columns; it is not an automatic DAG layout solver, although row spacing and edge routing have been improved.
- Code snippets are static evidence excerpts, not complete script listings or executed code.
- Dimension records are conservative. They do not inspect `.rds` internals or infer unrecorded dimensions from model objects.
- It cannot rerun, refine, or patch analyses from the browser.
- Per-figure source provenance is still incomplete because the underlying project records do not yet provide a full figure/table source map.
