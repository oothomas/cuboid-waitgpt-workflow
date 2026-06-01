#!/usr/bin/env python3
"""Package the WaitGPT-style workflow viewer as a portable zip archive.

The package is intentionally limited to the static viewer, provenance tables,
documentation, and preview assets. It does not include raw data or rerun any
analysis.
"""

from __future__ import annotations

import argparse
import os
import shutil
import socket
import sys
import textwrap
import urllib.request
import zipfile
from datetime import date
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PACKAGE_PARENT = PROJECT_ROOT / "outputs" / "packages"
PACKAGE_DIR = PACKAGE_PARENT / "cuboid_waitgpt_workflow_app"
ZIP_PATH = PACKAGE_PARENT / "cuboid_waitgpt_workflow_app.zip"

HTML_SOURCE = PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_waitgpt_react.html"

VENDOR_FILES = {
    "react.production.min.js": "https://unpkg.com/react@18/umd/react.production.min.js",
    "react-dom.production.min.js": "https://unpkg.com/react-dom@18/umd/react-dom.production.min.js",
    "babel.min.js": "https://unpkg.com/@babel/standalone/babel.min.js",
}

SCRIPT_REPLACEMENTS = {
    "https://unpkg.com/react@18/umd/react.production.min.js": "vendor/react.production.min.js",
    "https://unpkg.com/react-dom@18/umd/react-dom.production.min.js": "vendor/react-dom.production.min.js",
    "https://unpkg.com/@babel/standalone/babel.min.js": "vendor/babel.min.js",
}

COPY_GROUPS = {
    "data": [
        PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_nodes.csv",
        PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_nodes_edges.csv",
        PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_dimensions.csv",
    ],
    "docs": [
        PROJECT_ROOT / "docs" / "cuboid_waitgpt_workflow_audit.md",
        PROJECT_ROOT / "docs" / "cuboid_waitgpt_react_rework_notes.md",
    ],
    "figures": [
        PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_waitgpt_react_preview.png",
        PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_overview.png",
        PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_overview.svg",
        PROJECT_ROOT / "figures" / "cuboid_waitgpt_workflow_overview.mmd",
    ],
    "scripts": [
        PROJECT_ROOT / "scripts" / "28_generate_waitgpt_workflow_audit_artifacts.py",
        PROJECT_ROOT / "scripts" / "29_generate_waitgpt_react_workflow.py",
        Path(__file__).resolve(),
    ],
}


def ensure_sources_exist() -> None:
    sources = [HTML_SOURCE]
    for group_sources in COPY_GROUPS.values():
        sources.extend(group_sources)

    missing = [path for path in sources if not path.exists()]
    if missing:
        lines = "\n".join(f"  - {path}" for path in missing)
        raise FileNotFoundError(f"Required package sources are missing:\n{lines}")


def download_vendor_files(vendor_dir: Path) -> None:
    vendor_dir.mkdir(parents=True, exist_ok=True)
    for filename, url in VENDOR_FILES.items():
        destination = vendor_dir / filename
        with urllib.request.urlopen(url, timeout=60) as response:
            destination.write_bytes(response.read())


def rewrite_html() -> None:
    html = HTML_SOURCE.read_text(encoding="utf-8")
    for remote_url, local_path in SCRIPT_REPLACEMENTS.items():
        html = html.replace(remote_url, local_path)
    (PACKAGE_DIR / "index.html").write_text(html, encoding="utf-8")


def copy_artifacts() -> None:
    for relative_dir, paths in COPY_GROUPS.items():
        target_dir = PACKAGE_DIR / relative_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        for source in paths:
            shutil.copy2(source, target_dir / source.name)


def write_launcher() -> None:
    launcher = r'''#!/usr/bin/env python3
"""Serve the packaged Cuboid WaitGPT workflow viewer locally."""

from __future__ import annotations

import os
import socket
import sys
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def port_is_busy(port: int) -> bool:
    for host in ("127.0.0.1", "::1"):
        with socket.socket(socket.AF_INET6 if host == "::1" else socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.2)
            try:
                sock.connect((host, port))
            except OSError:
                continue
            return True
    return False


def choose_port(start: int = 8765, attempts: int = 20) -> int:
    for port in range(start, start + attempts):
        if port_is_busy(port):
            continue
        return port
    raise RuntimeError("Could not find an available localhost port.")


if __name__ == "__main__":
    package_dir = Path(__file__).resolve().parent
    os.chdir(package_dir)
    port = choose_port()
    url = f"http://localhost:{port}/index.html"
    print(f"Serving Cuboid WaitGPT workflow viewer from {package_dir}")
    print(f"Open: {url}")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    ThreadingHTTPServer(("127.0.0.1", port), SimpleHTTPRequestHandler).serve_forever()
'''
    command = """#!/bin/sh
cd "$(dirname "$0")"
python3 run_server.py
"""

    run_server = PACKAGE_DIR / "run_server.py"
    run_command = PACKAGE_DIR / "run_server.command"
    run_server.write_text(launcher, encoding="utf-8")
    run_command.write_text(command, encoding="utf-8")
    run_server.chmod(0o755)
    run_command.chmod(0o755)


def write_readme() -> None:
    readme = f"""# Cuboid WaitGPT Workflow Viewer

Packaged: {date.today().isoformat()}

Project root at packaging time:

`{PROJECT_ROOT}`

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
"""
    (PACKAGE_DIR / "README.md").write_text(textwrap.dedent(readme), encoding="utf-8")


def create_zip() -> None:
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()

    with zipfile.ZipFile(ZIP_PATH, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACKAGE_DIR.rglob("*")):
            archive.write(path, path.relative_to(PACKAGE_PARENT))


def package() -> None:
    ensure_sources_exist()
    PACKAGE_PARENT.mkdir(parents=True, exist_ok=True)
    if PACKAGE_DIR.exists():
        shutil.rmtree(PACKAGE_DIR)
    PACKAGE_DIR.mkdir(parents=True)

    download_vendor_files(PACKAGE_DIR / "vendor")
    rewrite_html()
    copy_artifacts()
    write_launcher()
    write_readme()
    create_zip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--print-paths",
        action="store_true",
        help="Print the package directory and zip path after packaging.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    package()
    if args.print_paths:
        print(f"Package directory: {PACKAGE_DIR}")
        print(f"Zip archive: {ZIP_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
