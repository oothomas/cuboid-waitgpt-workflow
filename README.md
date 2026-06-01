# Cuboid WaitGPT Workflow Viewer

Packaged: 2026-06-01

Project root at packaging time:

`/Users/oshanethomas/Desktop/CUBOID STUDY I/CUBOID_CH2_REDEVELOPMENT`

This archive contains a portable, static WaitGPT-style visualization of the
inferred cuboid form analysis workflow. It includes the interactive viewer,
local browser dependencies, provenance CSV files, audit notes, preview images,
and the scripts used to regenerate the viewer. It does not include raw data,
legacy data archives, or expensive analysis outputs beyond the workflow
visualization artifacts.

## Quick Start

Option 1, easiest on most computers:

```bash
python3 run_server.py
```

The launcher prints a local URL and opens the viewer in your default browser.
It starts at port `8765` and automatically tries nearby ports if needed.

Option 2:

```bash
python3 -m http.server 8765
```

Then open:

`http://localhost:8765/index.html`

Option 3:

Open `index.html` directly in a browser. The app is static and uses local
vendored JavaScript, but a local server is more reliable across browser
security settings.

## Included Files

- `index.html` - interactive React workflow viewer with embedded graph data.
- `vendor/` - local React, ReactDOM, and Babel browser scripts.
- `data/` - machine-readable nodes, edges, and data-dimension CSVs.
- `docs/` - workflow audit and React rework notes.
- `figures/` - preview image and original Mermaid overview artifacts.
- `scripts/` - generator and packaging scripts for reproducibility.
- `run_server.py` and `run_server.command` - local launch helpers.

## Notes

- No internet connection is required after unzipping the archive.
- Python is only needed for the local server helper. Python 3.8 or newer is
  sufficient.
- The workflow graph is a forensic/provenance visualization. It is not a
  computational rerun of the cuboid analyses.
