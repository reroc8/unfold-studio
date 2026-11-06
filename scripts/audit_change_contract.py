#!/usr/bin/env python3
"""Check a content-change ledger and its literal source/output evidence.

Exit codes: 0 contract checks passed, 1 definite error, 2 review needed.
Passing this script does not prove semantic equivalence, readability or rendered output.
"""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path


CONTRACT_KEYS = frozenset({"version", "task", "items"})
TASK_KEYS = frozenset({"reader", "purpose", "complete_when", "scope"})
ITEM_KEYS = frozenset({
    "id", "kind", "status", "source_evidence", "output_evidence",
    "note", "change_basis",
})
SOURCE_EVIDENCE_KEYS = frozenset({"file", "quote"})
ITEM_KINDS = frozenset({
    "object_scope", "condition", "modality", "sequence", "state_result",
    "missing_information", "behavior",
})
ITEM_STATUSES = frozenset({"preserved", "changed", "added", "omitted"})


class TextExtractor(HTMLParser):
    """Collect readable HTML text while ignoring scripts and style blocks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        for name in ("alt", "aria-label", "title"):
            value = attributes.get(name)
            if value and not self.skip_depth:
                self.parts.append(" " + value + " ")
        if tag in {"script", "style", "template"}:
            self.skip_depth += 1
        elif not self.skip_depth and tag in {
            "br", "p", "div", "section", "article", "li", "h1", "h2",
            "h3", "h4", "h5", "h6", "summary", "caption", "td", "th",
        }:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "template"}:
            self.skip_depth = max(0, self.skip_depth - 1)
        elif not self.skip_depth:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)

    def text(self):
        return " ".join("".join(self.parts).split())


def evidence_text(path: Path) -> str:
    """Read local text, using readable text for HTML and normalized spacing."""
    content = path.read_text(encoding="utf-8")
    if path.suffix.lower() in {".html", ".htm"}:
        parser = TextExtractor()
        parser.feed(content)
        return parser.text()
    return " ".join(content.split())


def normalized_quote(value: str) -> str:
    return " ".join(value.split())


def audit(
    contract,
    output_path: Path,
    output_text: str,
    contract_root: Path | None = None,
):
    """Return contract findings; pass never means semantic or reader acceptance."""
    report = {
        "status": "pass",
        "errors": [],
        "review_required": [],
        "scope": (
            "Checks ledger completeness and literal source/output evidence only; "
            "semantic equivalence, readability, layout and interactions are not verified."
        ),
        "semantic_equivalence_verified": False,
        "reader_understanding_verified": False,
        "output": str(output_path),
        "items": [],
    }

    def issue(kind, code, detail):
        item = {"code": code, "detail": detail}
        if item not in report[kind]:
            report[kind].append(item)

    def finish():
        report["status"] = (
            "fail" if report["errors"]
            else "review" if report["review_required"]
            else "pass"
        )
        return report

    if not isinstance(contract, dict):
        issue("errors", "invalid_contract", "The contract must be a JSON object.")
        return finish()
    unknown = sorted(set(contract) - CONTRACT_KEYS)
    missing = sorted(CONTRACT_KEYS - set(contract))
    if unknown or missing:
        issue(
            "errors",
            "invalid_contract",
            f"Top-level keys must be {sorted(CONTRACT_KEYS)}; "
            f"missing={missing}, unknown={unknown}.",
        )
        return finish()
    if contract["version"] != 1:
        issue("errors", "unsupported_version", "Only contract version 1 is supported.")

    task = contract["task"]
    if not isinstance(task, dict):
        issue("errors", "invalid_task", "task must be an object.")
    else:
        unknown = sorted(set(task) - TASK_KEYS)
        missing = sorted(TASK_KEYS - set(task))
        if unknown or missing:
            issue(
                "errors",
                "invalid_task",
                f"task keys must be {sorted(TASK_KEYS)}; "
                f"missing={missing}, unknown={unknown}.",
            )
        for key in sorted(TASK_KEYS & set(task)):
            if not isinstance(task[key], str) or not task[key].strip():
                issue("errors", "invalid_task", f"task.{key} must be nonempty text.")

    items = contract["items"]
    if not isinstance(items, list) or not items:
        issue("errors", "invalid_items", "items must be a nonempty array.")
        return finish()

    normalized_output = normalized_quote(output_text)
    seen_ids = set()
    source_cache = {}
    evidence_root = (contract_root or output_path.parent).resolve()
    if not items:
        return finish()

    for index, item in enumerate(items):
        label = f"items[{index}]"
        if not isinstance(item, dict):
            issue("errors", "invalid_item", f"{label} must be an object.")
            continue
        unknown = sorted(set(item) - ITEM_KEYS)
        required = {
            "id", "kind", "status", "source_evidence", "output_evidence",
        }
        missing = sorted(required - set(item))
        if unknown or missing:
            issue(
                "errors",
                "invalid_item",
                f"{label} keys are invalid; missing={missing}, unknown={unknown}.",
            )
            continue
        ident = item["id"]
        kind = item["kind"]
        status = item["status"]
        if not isinstance(ident, str) or not ident.strip():
            issue("errors", "invalid_item", f"{label}.id must be nonempty text.")
            continue
        if ident in seen_ids:
            issue("errors", "duplicate_item_id", f"Duplicate item id {ident!r}.")
        seen_ids.add(ident)
        if not isinstance(kind, str) or kind not in ITEM_KINDS:
            issue(
                "errors",
                "invalid_kind",
                f"{ident!r}.kind must be one of {sorted(ITEM_KINDS)}.",
            )
        valid_status = isinstance(status, str) and status in ITEM_STATUSES
        if not valid_status:
            issue(
                "errors",
                "invalid_status",
                f"{ident!r}.status must be one of {sorted(ITEM_STATUSES)}.",
            )

        note = item.get("note")
        basis = item.get("change_basis")
        if "note" in item and (not isinstance(note, str) or not note.strip()):
            issue("errors", "invalid_note", f"{ident!r}.note must be nonempty text when present.")
        if "change_basis" in item and (
            not isinstance(basis, str) or not basis.strip()
        ):
            issue(
                "errors",
                "invalid_change_basis",
                f"{ident!r}.change_basis must be nonempty text when present.",
            )

        source_evidence = item["source_evidence"]
        output_evidence = item["output_evidence"]
        if not isinstance(source_evidence, list):
            issue(
                "errors",
                "invalid_source_evidence",
                f"{ident!r}.source_evidence must be an array.",
            )
            source_evidence = []
        if not isinstance(output_evidence, list):
            issue(
                "errors",
                "invalid_output_evidence",
                f"{ident!r}.output_evidence must be an array.",
            )
            output_evidence = []

        if valid_status and status in {"preserved", "changed", "omitted"} and not source_evidence:
            issue(
                "errors",
                "missing_source_evidence",
                f"{ident!r}.{status} requires at least one source quote.",
            )
        if valid_status and status in {"preserved", "changed", "added"} and not output_evidence:
            issue(
                "errors",
                "missing_output_evidence",
                f"{ident!r}.{status} requires at least one output quote.",
            )
        if valid_status and status in {"changed", "added", "omitted"} and (
            not isinstance(basis, str) or not basis.strip()
        ):
            issue(
                "errors",
                "missing_change_basis",
                f"{ident!r}.{status} requires change_basis explaining the change.",
            )
        if valid_status and status == "omitted" and output_evidence:
            issue(
                "errors",
                "omitted_with_output_evidence",
                f"{ident!r} is omitted and must not claim an output quote.",
            )

        resolved_sources = []
        for evidence_index, evidence in enumerate(source_evidence):
            detail_label = f"{ident!r}.source_evidence[{evidence_index}]"
            if (
                not isinstance(evidence, dict)
                or set(evidence) != SOURCE_EVIDENCE_KEYS
            ):
                issue(
                    "errors",
                    "invalid_source_evidence",
                    f"{detail_label} must contain only file and quote.",
                )
                continue
            file_value = evidence["file"]
            quote = evidence["quote"]
            if (
                not isinstance(file_value, str)
                or not file_value.strip()
                or not isinstance(quote, str)
                or not quote.strip()
            ):
                issue(
                    "errors",
                    "invalid_source_evidence",
                    f"{detail_label} needs nonempty file and quote text.",
                )
                continue
            source_path = Path(file_value)
            if not source_path.is_absolute():
                source_path = evidence_root / source_path
            source_path = source_path.resolve()
            resolved_sources.append(str(source_path))
            if source_path not in source_cache:
                try:
                    source_cache[source_path] = evidence_text(source_path)
                except (OSError, UnicodeError) as error:
                    issue(
                        "errors",
                        "source_read_error",
                        f"Could not read {source_path}: {error}",
                    )
                    source_cache[source_path] = None
            source_text = source_cache[source_path]
            wanted = normalized_quote(quote)
            if source_text is None:
                continue
            if wanted not in source_text:
                issue(
                    "errors",
                    "source_quote_missing",
                    f"{ident!r}: quote was not found in {source_path}: {quote!r}",
                )

        valid_output_quotes = []
        for evidence_index, quote in enumerate(output_evidence):
            if not isinstance(quote, str) or not quote.strip():
                issue(
                    "errors",
                    "invalid_output_evidence",
                    f"{ident!r}.output_evidence[{evidence_index}] must be nonempty text.",
                )
                continue
            valid_output_quotes.append(quote)
            wanted = normalized_quote(quote)
            if wanted not in normalized_output:
                issue(
                    "errors",
                    "output_quote_missing",
                    f"{ident!r}: output quote was not found: {quote!r}",
                )

        report["items"].append({
            "id": ident,
            "kind": kind,
            "status": status,
            "source_files": resolved_sources,
            "output_quotes": valid_output_quotes,
        })
        if valid_status and status != "preserved":
            issue(
                "review_required",
                f"{status}_requires_review",
                f"{ident!r} is marked {status!r}; verify that the new meaning, "
                "scope and operational result are intentional and supported.",
            )

    return finish()


def source_paths(contract, contract_root: Path) -> list[Path]:
    """Collect declared source paths without trusting malformed entries."""
    paths = []
    if not isinstance(contract, dict) or not isinstance(contract.get("items"), list):
        return paths
    for item in contract["items"]:
        if not isinstance(item, dict) or not isinstance(item.get("source_evidence"), list):
            continue
        for evidence in item["source_evidence"]:
            if not isinstance(evidence, dict):
                continue
            file_value = evidence.get("file")
            if not isinstance(file_value, str) or not file_value.strip():
                continue
            path = Path(file_value)
            if not path.is_absolute():
                path = contract_root / path
            paths.append(path.resolve())
    return paths


def protects_input(report: Path, inputs: list[Path]) -> bool:
    for source in inputs:
        if report.resolve() == source.resolve():
            return True
        try:
            if report.exists() and source.exists() and report.samefile(source):
                return True
        except OSError:
            return True
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        contract = json.loads(args.contract.read_text(encoding="utf-8"))
        output_text = evidence_text(args.output)
        if args.report and protects_input(
            args.report,
            [
                args.contract,
                args.output,
                *source_paths(contract, args.contract.parent.resolve()),
            ],
        ):
            raise ValueError(
                "Report must not overwrite the contract, output or source evidence."
            )
        result = audit(
            contract,
            args.output,
            output_text,
            contract_root=args.contract.parent,
        )
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            args.report.write_text(rendered, encoding="utf-8")
        print(rendered, end="")
        return {"pass": 0, "fail": 1, "review": 2}[result["status"]]
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as error:
        print(
            json.dumps(
                {
                    "status": "review",
                    "errors": [],
                    "review_required": [{
                        "code": "input_error",
                        "detail": str(error),
                    }],
                    "semantic_equivalence_verified": False,
                    "reader_understanding_verified": False,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
