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
        self.assertEqual(embedded_download("Unfold-Studio-制作规范.md"), STANDARD)

    def test_prompt_contains_checkable_contracts(self):
        headings = ["1. 读者任务", "2. 内容契约", "3. 解释分工", "4. 验收记录"]
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertIn(heading, PROMPT)

    def test_prompt_contains_change_contract_trigger(self):
        self.assertIn("change-contract.json", PROMPT)
        self.assertIn("audit_change_contract.py", PROMPT)
        self.assertIn("changed`、`added`、`omitted", PROMPT)


if __name__ == "__main__":
    unittest.main()
