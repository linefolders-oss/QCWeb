#!/usr/bin/env python3
"""Emit LessonEmbed inventory for production audit reports (markdown table rows)."""

from __future__ import annotations

import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DOCS = PROJECT / "src/content/docs"
PUBLIC = PROJECT / "public"

BLOCK_RE = re.compile(
    r'<LessonEmbed\b[\s\S]*?src="(?P<src>[^"?]+)"[\s\S]*?title="(?P<title>[^"]+)"',
)
# lesson path from file location under docs/
DOCS_PREFIX = DOCS.as_posix() + "/"


def lesson_route(mdx: Path) -> str:
    rel = mdx.relative_to(DOCS).as_posix()
    if rel == "index.mdx":
        return "/"
    route = "/" + rel.replace("index.mdx", "").replace(".mdx", "")
    return route if route.endswith("/") else route + "/"


def static_checks(html_path: Path) -> tuple[str, str]:
    if not html_path.is_file():
        return "FAIL", "missing HTML"
    text = html_path.read_text(encoding="utf-8", errors="replace")
    issues: list[str] = []
    for m in re.finditer(r'''(?:src|href)=["']([^"']+\.(?:js|css|png|svg|webp|gif))["']''', text):
        ref = m.group(1)
        if ref.startswith(("http://", "https://", "//")):
            if "localhost" in ref or "127.0.0.1" in ref:
                issues.append(f"localhost ref {ref}")
            continue
        if ref.startswith("/"):
            asset = PUBLIC / ref.lstrip("/")
        else:
            asset = (html_path.parent / ref).resolve()
            try:
                asset.relative_to(PUBLIC.resolve())
            except ValueError:
                issues.append(f"outside public {ref}")
                continue
        if not asset.is_file():
            issues.append(f"missing {ref}")
    if issues:
        return "FAIL", "; ".join(issues[:3])
    return "PASS", "files resolve under public/"


def main() -> None:
    rows: list[tuple[str, str, str, str, str, str]] = []
    runtime_tested = {
        "/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/animations/first-matrix-eigenvectors.html": "PASS (local iframe play)",
        "/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/animations/quantum-x-gate.html": "PASS (local iframe play, same fix)",
    }
    for mdx in sorted(DOCS.rglob("*.mdx")):
        body = mdx.read_text(encoding="utf-8")
        if "<LessonEmbed" not in body:
            continue
        route = lesson_route(mdx)
        for match in BLOCK_RE.finditer(body):
            src = match.group("src")
            title = match.group("title")
            html = PUBLIC / src.lstrip("/")
            static, detail = static_checks(html)
            runtime = runtime_tested.get(src, "NEEDS MANUAL TESTING")
            result = (
                "FAIL"
                if static == "FAIL"
                else ("PASS" if runtime.startswith("PASS") else "NEEDS MANUAL TESTING")
            )
            rows.append((title[:60], route, src, static, runtime, result))

    print(f"| Demonstration | Lesson | Static validation | Runtime validation | Result |")
    print(f"|---|---|---|---|---|")
    for title, route, src, static, runtime, result in rows:
        safe_title = title.replace("|", "\\|")
        print(f"| {safe_title} | `{route}` | {static} | {runtime} | {result} |")
    print(f"\nTotal embeds: {len(rows)}", file=__import__("sys").stderr)


if __name__ == "__main__":
    main()