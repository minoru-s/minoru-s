#!/usr/bin/env python3
"""Refresh only the small list of recently pushed public repositories."""

from __future__ import annotations

import json
import os
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

USERNAME = "minoru-s"
README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- recent:start -->"
END = "<!-- recent:end -->"

# Prefer product names over repository slugs and potentially stale descriptions.
LABELS = {
    "3dgs": "3DGS Lab",
    "availability-calendar": "Availability Calendar",
    "bib-generator": "BibGenerator",
    "curved-scan": "CurveScan",
    "mapping-plus": "Mapping Plus",
    "mocap": "Mocap Plus",
    "pdf-injection-detector": "PDFender",
    "pdf-raster-exporter": "PDF Raster Exporter",
    "portfolio": "Portfolio",
    "timer": "Focus Timer",
    "video-shrinker": "Video Shrinker",
    "voice-transcriber": "Rizuno",
    "yurutask": "YuruTask",
}


def fetch_repositories() -> list[dict]:
    request = Request(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": f"{USERNAME}-profile-readme",
        },
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def render(repositories: list[dict]) -> str:
    links = []
    for repo in sorted(repositories, key=lambda r: r["pushed_at"] or "", reverse=True):
        name = repo["name"]
        if (
            repo["private"] or repo["fork"] or repo["archived"]
            or name == USERNAME or not repo["pushed_at"]
        ):
            continue
        label = escape(LABELS.get(name, name))
        links.append(f'<a href="https://github.com/{USERNAME}/{escape(name)}">{label}</a>')
        if len(links) == 4:
            break
    if not links:
        raise RuntimeError("No public projects returned. Keeping the previous list.")
    return "<sub>Recently updated &nbsp; · &nbsp; " + " &nbsp; · &nbsp; ".join(links) + "</sub>"


def main() -> None:
    readme = README.read_text(encoding="utf-8")
    if readme.count(START) != 1 or readme.count(END) != 1 or readme.index(START) > readme.index(END):
        raise RuntimeError("Invalid README activity markers")
    before = readme.split(START)[0]
    after = readme.split(END)[1]
    block = f"{START}\n{render(fetch_repositories())}\n{END}"
    README.write_text(f"{before}{block}{after}", encoding="utf-8")


if __name__ == "__main__":
    main()
