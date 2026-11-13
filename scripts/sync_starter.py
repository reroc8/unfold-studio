#!/usr/bin/env python3
"""Sync the Unfold Studio prompt and authoring standard into the HTML starter."""

from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STARTER = ROOT / "assets" / "starter.html"
PROMPT = ROOT / "assets" / "unfold-prompt.txt"
STANDARD = ROOT / "references" / "authoring-standard.md"


def data_url(content: bytes, media_type: str) -> str:
    payload = base64.b64encode(content).decode("ascii")
    return f"data:{media_type};base64,{payload}"


def javascript_string(value: str) -> str:
    """Encode JSON text so HTML cannot treat prompt content as a script close tag."""
    encoded = json.dumps(value, ensure_ascii=False)
    backslash_u = chr(92) + "u"
    for character, code in [
        ("&", "0026"),
        ("<", "003c"),
        (">", "003e"),
        (chr(0x2028), "2028"),
        (chr(0x2029), "2029"),
    ]:
        encoded = encoded.replace(character, backslash_u + code)
    return encoded


def replace_once(pattern: str, replacement: str, text: str, label: str) -> str:
    updated, count = re.subn(pattern, lambda _match: replacement, text, count=1, flags=re.S)
    if count != 1:
        raise SystemExit(f"could not update {label}: expected one match, found {count}")
    return updated


def replace_exact_once(old: str, new: str, text: str, label: str) -> str:
    count = text.count(old)
    if count == 0 and new in text:
        return text
    if count != 1:
        raise SystemExit(f"could not update {label}: expected one match, found {count}")
    return text.replace(old, new, 1)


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

    for old, new, label in [
        ("<title>可修改的单文件 HTML 模板 · 示例内容</title>",
         "<title>Unfold Studio · 单文件知识展开模板</title>", "page title"),
        ("清楚的一页 / HTML 模板", "Unfold Studio / 知识展开", "brand"),
        ("配套制作规范", "配套写作指南", "hero resource label"),
        ("下载完整制作规范", "下载写作与成品指南", "standard download label"),
        ("统一设计，清楚表达，按需展开。",
         "把知识展开，让读者看懂、能做、能查。", "footer motto"),
        ("a.download = 'HTML制作简报.txt'",
         "a.download = 'Unfold-Studio-制作简报.txt'", "brief filename"),
        ("已请求浏览器下载 HTML制作简报.txt",
         "已请求浏览器下载 Unfold-Studio-制作简报.txt", "brief download status"),
    ]:
        starter = replace_exact_once(old, new, starter, label)

    preview = f'<code id="task-brief">{html.escape(prompt, quote=False)}</code>'
    starter = replace_once(
        r'<code id="task-brief">.*?</code>',
        preview,
        starter,
        "prompt preview",
    )

    pattern_json = javascript_string(prompt)
    starter = replace_once(
        r'const pattern = "(?:\\.|[^"\\])*";',
        f"const pattern = {pattern_json};",
        starter,
        "JavaScript prompt pattern",
    )

    starter = replace_exact_once(
        'download="高质量HTML生成提示词.txt"',
        'download="Unfold-Studio-制作简报.txt"',
        starter,
        "prompt download filename",
    )
    starter = replace_exact_once(
        'download="Unfold-Studio-制作规范.md"',
        'download="Unfold-Studio-写作与成品指南.md"',
        starter,
        "standard download filename",
    )

    starter = replace_download_link(
        starter,
        "Unfold-Studio-制作简报.txt",
        data_url(PROMPT.read_bytes(), "text/plain;charset=utf-8"),
    )
    starter = replace_download_link(
        starter,
        "Unfold-Studio-写作与成品指南.md",
        data_url(STANDARD.read_bytes(), "text/markdown;charset=utf-8"),
    )

    if STARTER.read_text(encoding="utf-8") != starter:
        STARTER.write_text(starter, encoding="utf-8")
        print(f"updated {STARTER}")
    else:
        print(f"unchanged {STARTER}")


if __name__ == "__main__":
    main()
