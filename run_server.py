#!/usr/bin/env python3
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
