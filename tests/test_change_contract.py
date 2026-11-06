"""Behavioral regressions for content-change evidence ledgers."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "audit_change_contract.py"
spec = importlib.util.spec_from_file_location("audit_change_contract", SCRIPT)
guard = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = guard
spec.loader.exec_module(guard)


def contract(items):
    return {
        "version": 1,
        "task": {
            "reader": "第一次使用后台的管理员",
            "purpose": "核对导出条件和结果",
            "complete_when": "能判断谁可以导出以及成功是什么",
            "scope": "只修改说明，不改变功能",
        },
        "items": items,
    }


def preserved_item():
    return {
        "id": "export-scope",
        "kind": "object_scope",
        "status": "preserved",
        "source_evidence": [{
            "file": "before.md",
            "quote": "所有管理员都可以导出已审核记录",
        }],
        "output_evidence": ["所有管理员都可以导出已审核记录"],
        "note": "范围和对象没有缩小",
    }


class ChangeContractTests(unittest.TestCase):
    def make_files(self, directory):
        root = Path(directory)
        output = root / "after.html"
        output.write_text(
            "<main><p>所有管理员都可以导出已审核记录</p></main>",
            encoding="utf-8",
        )
        return output

    def result(self, items, output_text="所有管理员都可以导出已审核记录"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "before.md").write_text(
                "所有管理员都可以导出已审核记录", encoding="utf-8"
            )
            output = root / "after.html"
            return guard.audit(
                contract(items),
                output,
                output_text,
                contract_root=root,
            )

    def test_preserved_item_with_evidence_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "before.md").write_text(
                "所有管理员都可以导出已审核记录", encoding="utf-8"
            )
            (root / "after.html").write_text(
                "<p>所有管理员都可以导出已审核记录</p>", encoding="utf-8"
            )
            result = guard.audit(
                contract([preserved_item()]),
                root / "after.html",
                guard.evidence_text(root / "after.html"),
                contract_root=root,
            )
            self.assertEqual(result["status"], "pass", result)
            self.assertFalse(result["semantic_equivalence_verified"])
            self.assertFalse(result["reader_understanding_verified"])

    def test_html_evidence_uses_readable_text(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "guide.html"
            path.write_text(
                "<p>所有 <strong>管理员</strong> 都可以导出</p>",
                encoding="utf-8",
            )
            self.assertEqual(
                guard.evidence_text(path),
                "所有 管理员 都可以导出",
            )

    def test_missing_source_quote_fails(self):
        item = preserved_item()
        item["source_evidence"][0]["quote"] = "所有访客都可以导出"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "before.md").write_text(
                "所有管理员都可以导出已审核记录", encoding="utf-8"
            )
            (root / "after.html").write_text(
                "所有管理员都可以导出已审核记录", encoding="utf-8"
            )
            result = guard.audit(
                contract([item]),
                root / "after.html",
                guard.evidence_text(root / "after.html"),
                contract_root=root,
            )
            self.assertEqual(result["status"], "fail", result)
            self.assertIn(
                "source_quote_missing",
                {error["code"] for error in result["errors"]},
            )

    def test_missing_output_quote_fails(self):
        item = preserved_item()
        item["output_evidence"] = ["所有管理员都可以导出全部记录"]
        result = self.result([item])
        self.assertEqual(result["status"], "fail", result)
        self.assertIn(
            "output_quote_missing",
            {error["code"] for error in result["errors"]},
        )

    def test_changed_requires_basis_and_human_review(self):
        item = preserved_item()
        item["status"] = "changed"
        item["output_evidence"] = ["已审核记录可以导出"]
        without_basis = self.result([item], "已审核记录可以导出")
        self.assertEqual(without_basis["status"], "fail", without_basis)
        self.assertIn(
            "missing_change_basis",
            {error["code"] for error in without_basis["errors"]},
        )
        item["change_basis"] = "用户要求突出已审核记录"
        reviewed = self.result([item], "已审核记录可以导出")
        self.assertEqual(reviewed["status"], "review", reviewed)
        self.assertIn(
            "changed_requires_review",
            {issue["code"] for issue in reviewed["review_required"]},
        )

    def test_added_and_omitted_need_evidence_and_review(self):
        added = {
            "id": "example",
            "kind": "condition",
            "status": "added",
            "source_evidence": [],
            "output_evidence": ["只有材料齐全才可导出"],
            "change_basis": "用户要求补充判断条件",
        }
        omitted = {
            "id": "failure",
            "kind": "state_result",
            "status": "omitted",
            "source_evidence": [{
                "file": "before.md",
                "quote": "导出失败后可以重试",
            }],
            "output_evidence": [],
            "change_basis": "用户确认不再说明失败状态",
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "before.md").write_text(
                "导出失败后可以重试", encoding="utf-8"
            )
            (root / "after.html").write_text(
                "只有材料齐全才可导出", encoding="utf-8"
            )
            result = guard.audit(
                contract([added, omitted]),
                root / "after.html",
                guard.evidence_text(root / "after.html"),
                contract_root=root,
            )
            self.assertEqual(result["status"], "review", result)
            self.assertEqual(
                {
                    issue["code"] for issue in result["review_required"]
                },
                {"added_requires_review", "omitted_requires_review"},
            )

    def test_duplicate_ids_and_invalid_kind_fail(self):
        first = preserved_item()
        second = preserved_item()
        second["kind"] = "readability"
        result = self.result([first, second])
        self.assertEqual(result["status"], "fail", result)
        codes = {error["code"] for error in result["errors"]}
        self.assertIn("duplicate_item_id", codes)
        self.assertIn("invalid_kind", codes)

    def test_invalid_status_fails_without_crashing(self):
        item = preserved_item()
        item["status"] = []
        result = self.result([item])
        self.assertEqual(result["status"], "fail", result)
        self.assertIn(
            "invalid_status",
            {error["code"] for error in result["errors"]},
        )

    def test_unknown_contract_keys_fail_closed(self):
        value = contract([preserved_item()])
        value["summary"] = "看似漂亮的总结不能替代逐项证据"
        local = Path("/tmp/example-output.html")
        result = guard.audit(
            value,
            local,
            "所有管理员都可以导出已审核记录",
            contract_root=ROOT,
        )
        self.assertEqual(result["status"], "fail", result)
        self.assertEqual(result["errors"][0]["code"], "invalid_contract")

    def test_cli_exit_codes_report_and_input_immutability(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = root / "before.md"
            before.write_text("所有管理员都可以导出已审核记录", encoding="utf-8")
            after = self.make_files(directory)
            spec_path = root / "change-contract.json"
            spec_path.write_text(
                json.dumps(contract([preserved_item()]), ensure_ascii=False),
                encoding="utf-8",
            )
            report = root / "change-report.json"
            run = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(spec_path),
                    "--output",
                    str(after),
                    "--report",
                    str(report),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(
                json.loads(report.read_text(encoding="utf-8"))["status"],
                "pass",
            )
            self.assertEqual(
                before.read_text(encoding="utf-8"),
                "所有管理员都可以导出已审核记录",
            )
            self.assertEqual(
                after.read_text(encoding="utf-8"),
                "<main><p>所有管理员都可以导出已审核记录</p></main>",
            )

    def test_report_cannot_overwrite_contract_or_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = root / "before.md"
            before.write_text("所有管理员都可以导出已审核记录", encoding="utf-8")
            after = self.make_files(directory)
            spec_path = root / "change-contract.json"
            spec_text = json.dumps(contract([preserved_item()]), ensure_ascii=False)
            spec_path.write_text(spec_text, encoding="utf-8")
            output_text = after.read_text(encoding="utf-8")
            for report in [spec_path, after]:
                with self.subTest(report=report.name):
                    spec_path.write_text(spec_text, encoding="utf-8")
                    after.write_text(output_text, encoding="utf-8")
                    run = subprocess.run(
                        [
                            sys.executable,
                            str(SCRIPT),
                            str(spec_path),
                            "--output",
                            str(after),
                            "--report",
                            str(report),
                        ],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
                    self.assertEqual(
                        spec_path.read_text(encoding="utf-8"), spec_text
                    )
                    self.assertEqual(after.read_text(encoding="utf-8"), output_text)

    def test_report_cannot_overwrite_source_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = root / "before.md"
            before.write_text("所有管理员都可以导出已审核记录", encoding="utf-8")
            after = self.make_files(directory)
            spec_path = root / "change-contract.json"
            spec_path.write_text(
                json.dumps(contract([preserved_item()]), ensure_ascii=False),
                encoding="utf-8",
            )
            before_text = before.read_text(encoding="utf-8")
            run = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    str(spec_path),
                    "--output",
                    str(after),
                    "--report",
                    str(before),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
            self.assertEqual(before.read_text(encoding="utf-8"), before_text)


if __name__ == "__main__":
    unittest.main()
