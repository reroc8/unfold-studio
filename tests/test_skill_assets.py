"""Keep the starter's prompt preview and embedded downloads in sync."""

from __future__ import annotations

import base64
import html
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STARTER = (ROOT / "assets" / "starter.html").read_text(encoding="utf-8")
PROMPT = (ROOT / "assets" / "unfold-prompt.txt").read_text(encoding="utf-8")
STANDARD = (ROOT / "references" / "authoring-standard.md").read_text(encoding="utf-8")


def embedded_download(filename: str) -> str:
    pattern = rf'<a href="data:([^"]+)" download="{re.escape(filename)}">'
    match = re.search(pattern, STARTER)
    if not match:
        raise AssertionError(f"missing embedded download: {filename}")
    header, payload = match.group(1).split(",", 1)
    if ";base64" not in header:
        raise AssertionError(f"download is not base64 encoded: {filename}")
    return base64.b64decode(payload).decode("utf-8")


class SkillAssetTests(unittest.TestCase):
    def test_prompt_preview_matches_canonical_prompt(self):
        match = re.search(r'<code id="task-brief">(.*?)</code>', STARTER, re.S)
        self.assertIsNotNone(match)
        self.assertEqual(html.unescape(match.group(1)), PROMPT)

    def test_javascript_pattern_matches_canonical_prompt(self):
        match = re.search(r'const pattern = ("(?:\\.|[^"\\])*");', STARTER)
        self.assertIsNotNone(match)
        self.assertEqual(json.loads(match.group(1)), PROMPT)

    def test_embedded_prompt_download_matches_canonical_prompt(self):
        self.assertEqual(embedded_download("Unfold-Studio-制作简报.txt"), PROMPT)

    def test_embedded_standard_download_matches_reference(self):
        self.assertEqual(
            embedded_download("Unfold-Studio-写作与成品指南.md"),
            STANDARD,
        )

    def test_prompt_contains_four_plain_language_steps(self):
        headings = [
            "1. 谁来看，要弄懂什么",
            "2. 哪些意思不能讲歪",
            "3. 怎么讲才容易懂",
            "4. 怎么确认真的更好读",
        ]
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertIn(heading, PROMPT)


if __name__ == "__main__":
    unittest.main()
