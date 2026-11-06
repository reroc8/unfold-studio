#!/usr/bin/env python3
"""Sync the canonical prompt and quality standard into the single-file starter."""

from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "assets" / "starter.html"
PROMPT = ROOT / "assets" / "html-quality-prompt.txt"
STANDARD = ROOT / "references" / "quality-standard.md"


def data_url(content: bytes, media_type: str) -> str:
    payload = base64.b64encode(content).decode("ascii")
    return f"data:{media_type};base64,{payload}"


def replace_once(pattern: str, replacement: str, text: str, label: str) -> str:
    updated, count = re.subn(pattern, lambda _match: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise SystemExit(f"could not update {label}: expected one match, found {count}")
    return updated


def replace_download_link(text: str, filename: str, url: str) -> str:
    pattern = rf'(<a href=")data:[^"]*(" download="{re.escape(filename)}">)'
    updated, count = re.subn(pattern, lambda match: match.group(1) + url + match.group(2), text)
    if count != 1:
        raise SystemExit(f"could not update download link {filename}: expected one match, found {count}")
    return updated


def main() -> None:
    prompt = PROMPT.read_text(encoding="utf-8")
    standard = STANDARD.read_text(encoding="utf-8")
    starter = STARTER.read_text(encoding="utf-8")

    preview = f'<code id="task-brief">{html.escape(prompt, quote=False)}</code>'
    starter = replace_once(
        r'<code id="task-brief">.*?</code>',
        preview,
        starter,
        "prompt preview",
    )

    pattern_json = json.dumps(prompt, ensure_ascii=False)
    starter = replace_once(
        r'const pattern = "(?:\\.|[^"\\])*";',
        f"const pattern = {pattern_json};",
        starter,
        "JavaScript prompt pattern",
    )

    starter = replace_download_link(
        starter,
        "高质量HTML生成提示词.txt",
        data_url(PROMPT.read_bytes(), "text/plain;charset=utf-8"),
    )
    starter = replace_download_link(
        starter,
        "HTML质量标准.md",
        data_url(STANDARD.read_bytes(), "text/markdown;charset=utf-8"),
    )

    if STARTER.read_text(encoding="utf-8") != starter:
        STARTER.write_text(starter, encoding="utf-8")
        print(f"updated {STARTER}")
    else:
        print(f"unchanged {STARTER}")


if __name__ == "__main__":
    main()
