#!/usr/bin/env python3
"""Compare static HTML navigation before/after a content merge (stdlib only).

Exit codes: 0 structural checks passed, 1 definite regression, 2 review needed.
This does not evaluate content equivalence, CSS visibility, JavaScript or layout.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote

VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
OWNERS = frozenset({"section", "article", "li", "figure"})
SKIP_TEXT = frozenset({"script", "style", "template"})


@dataclass(eq=False)
class Node:
    tag: str
    attrs: dict
    parent: Node | None = None
    order: int = 0
    children: list = field(default_factory=list)

    def descendants(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.descendants()

    def ancestors(self):
        node = self.parent
        while node is not None:
            yield node
            node = node.parent

    def text(self):
        if self.tag in SKIP_TEXT:
            return ""
        return " ".join(" ".join(c.text() if isinstance(c, Node) else c
                                  for c in self.children).split())


class Document(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node("document", {})
        self.stack = [self.root]
        self.nodes = []
        self.parse_notes = []
        self.feed(html)
        self.close()
        self.ids = defaultdict(list)
        for node in self.nodes:
            if node.attrs.get("id"):
                self.ids[node.attrs["id"]].append(node)
        self.headings = [n for n in self.nodes if rank(n) is not None
                         and not any(a.tag in {"nav", *SKIP_TEXT} for a in n.ancestors())]
        if len(self.stack) > 1:
            self.parse_notes.append("Unclosed elements; browser DOM may differ from the parsed source.")

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.stack[-1], len(self.nodes))
        self.stack[-1].children.append(node)
        self.nodes.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.stack[-1].tag == tag:
            self.stack.pop()
            return
        self.parse_notes.append("Non-matching close tag: " + tag)
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, text):
        self.stack[-1].children.append(text)


def rank(node):
    if re.fullmatch(r"h[1-6]", node.tag):
        return int(node.tag[1])
    if node.attrs.get("role") == "heading":
        value = node.attrs.get("aria-level") or ""
        if value.isdigit() and int(value) > 0:
            return int(value)
    return None


def fragment(node):
    href = node.attrs.get("href", "") or ""
    return unquote(href[1:]) if node.tag == "a" and href.startswith("#") and len(href) > 1 else None


def within(node, container):
    return node is container or container in node.ancestors()


def title(node, doc):
    if rank(node) is not None:
        return node.text()
    for child in node.descendants():
        if rank(child) is not None or child.tag in {"summary", "caption", "legend"}:
            if child.text():
                return child.text()
    if node.attrs.get("aria-label"):
        return node.attrs["aria-label"].strip()
    labelled = (node.attrs.get("aria-labelledby") or "").split()
    return " ".join(doc.ids[x][0].text() for x in labelled if len(doc.ids[x]) == 1)


def select_navigation(doc, nav_id):
    if nav_id is not None:
        found = doc.ids.get(nav_id, [])
        if len(found) != 1:
            return None, f"Navigation container ID {nav_id!r} does not identify exactly one element."
        candidate = found[0]
        if not any(fragment(n) for n in candidate.descendants()):
            return None, f"Navigation container {nav_id!r} has no static #fragment links."
        return candidate, None
    candidates = [n for n in doc.nodes if n.tag == "nav"
                  and any(fragment(c) for c in n.descendants())]
    if len(candidates) != 1:
        return None, f"Found {len(candidates)} nav elements with static #fragment links; specify the container ID."
    return candidates[0], None


def accessible_text(node):
    """Read simple visible link content; this is not a full accessible-name algorithm."""
    if node.tag in SKIP_TEXT or "hidden" in node.attrs:
        return ""
    if (node.attrs.get("aria-hidden") or "").lower() == "true":
        return ""
    if node.tag == "img":
        return (node.attrs.get("alt") or "").strip()
    parts = [accessible_text(child) if isinstance(child, Node) else child
             for child in node.children]
    return " ".join(" ".join(parts).split())


def navigation_label(link, doc):
    labelledby = link.attrs.get("aria-labelledby")
    if labelledby is not None:
        refs = labelledby.split()
        labels = []
        for ident in refs:
            matches = doc.ids.get(ident, [])
            if len(matches) != 1:
                return None
            label = matches[0].text().strip()
            if not label:
                return None
            labels.append(label)
        return " ".join(labels) if labels else None
    if "aria-label" in link.attrs:
        return (link.attrs.get("aria-label") or "").strip()
    label = accessible_text(link).strip()
    if not label and "hidden" in link.attrs:
        label = link.text().strip()
    return label


def entries_for(nav, doc):
    anchors = [n for n in nav.descendants() if fragment(n)]
    entries = []
    for link in anchors:
        ancestors = []
        for ancestor in link.ancestors():
            if ancestor is nav:
                break
            ancestors.append(ancestor)
        lists = [n for n in ancestors if n.tag in {"ol", "ul"}]
        lis = [n for n in ancestors if n.tag == "li"]
        parent = None
        if lis:
            for owner in lis[1:]:
                candidate = next((a for a in anchors
                                  if next((n for n in a.ancestors() if n.tag == "li"), None) is owner), None)
                if candidate is not None:
                    parent = fragment(candidate)
                    break
        entries.append({"target": fragment(link), "label": navigation_label(link, doc),
                        "depth": max(1, len(lists)), "parent": parent})
    return entries


def target_contains(parent, child, doc):
    if rank(parent) is None:
        return within(child, parent)
    end = next((h.order for h in doc.headings
                if h.order > parent.order and rank(h) <= rank(parent)), len(doc.nodes))
    return parent.order <= child.order < end


def audit(before_html, after_html, mapping=None, before_nav=None, after_nav=None):
    """Return structural findings; pass never means reader/browser acceptance."""
    report = {
        "status": "pass", "errors": [], "review_required": [],
        "before_entries": [], "after_entries": [], "mapping_results": [],
        "browser_render_verified": False,
        "manual_checks": ["Content meaning and lookup usefulness are not machine-verified.",
                          "CSS/JavaScript visibility, keyboard use and rendered layout are not verified."],
        "scope": "Static #fragment navigation, target ownership and heading structure; not a full HTML validator.",
    }

    def issue(kind, code, detail):
        item = {"code": code, "detail": detail}
        if item not in report[kind]:
            report[kind].append(item)

    def finish():
        report["status"] = "fail" if report["errors"] else "review" if report["review_required"] else "pass"
        return report

    before, after = Document(before_html), Document(after_html)
    for name, doc in [("before", before), ("after", after)]:
        for ident, nodes in doc.ids.items():
            if len(nodes) > 1:
                issue("errors", "duplicate_id", f"{name}: duplicate ID {ident!r} ({len(nodes)} elements).")
        for note in doc.parse_notes:
            issue("review_required", "source_parse", f"{name}: {note}")
    bnav, error = select_navigation(before, before_nav)
    if error:
        issue("review_required", "navigation_selection", "before: " + error)
    anav, error = select_navigation(after, after_nav)
    if error:
        issue("review_required", "navigation_selection", "after: " + error)
    if bnav is not None:
        report["before_entries"] = entries_for(bnav, before)
    if anav is not None:
        report["after_entries"] = entries_for(anav, after)
    if bnav is None or anav is None:
        return finish()
    old_entries, new_entries = report["before_entries"], report["after_entries"]
    for link in anav.descendants():
        if not fragment(link):
            continue
        for node in [link, *link.ancestors()]:
            if "hidden" in node.attrs or (node.attrs.get("aria-hidden") or "").lower() == "true":
                issue("review_required", "hidden_entry", f"Navigation entry {fragment(link)!r} is inside an explicitly hidden element; verify real entry availability.")
            if node.tag == "details" and "open" not in node.attrs:
                issue("review_required", "collapsed_entry", f"Navigation entry {fragment(link)!r} is in closed details; verify that the directory can be opened and used.")
    old_by_id, new_by_id = {}, {}
    for name, entries, by_id in [("before", old_entries, old_by_id), ("after", new_entries, new_by_id)]:
        for entry in entries:
            ident = entry["target"]
            if ident in by_id:
                issue("review_required", "duplicate_navigation_target", f"{name}: {ident!r} has more than one navigation entry.")
            by_id.setdefault(ident, entry)
            if entry["label"] is None:
                issue("review_required", "unresolved_entry_label", f"{name}: navigation entry {ident!r} uses an accessible name the static checker cannot resolve; verify it in a browser or screen reader.")
            elif not entry["label"]:
                issue("errors", "empty_entry_label", f"{name}: navigation entry {ident!r} has no accessible label.")
            if entry["depth"] > 1 and entry["parent"] is None:
                issue("review_required", "unresolved_parent", f"{name}: nested entry {ident!r} has no identifiable parent link.")

    for entry in new_entries:
        ident = entry["target"]
        nodes = after.ids.get(ident, [])
        if len(nodes) != 1:
            issue("errors", "missing_target", f"Navigation target {ident!r} does not resolve to one element.")
            continue
        target = nodes[0]
        if not target.text():
            issue("errors", "empty_target", f"Navigation target {ident!r} is an empty placeholder, not a content landing point.")
        elif not title(target, after):
            issue("review_required", "unstructured_target", f"Target {ident!r} has text but no identifiable heading; inspect its landing precision.")
        for node in [target, *target.ancestors()]:
            if "hidden" in node.attrs or (node.attrs.get("aria-hidden") or "").lower() == "true":
                issue("review_required", "hidden_target", f"Target {ident!r} is inside an explicitly hidden element; verify real navigation behavior.")
            if node.tag == "details" and "open" not in node.attrs:
                issue("review_required", "collapsed_target", f"Target {ident!r} is in closed details; verify that navigation reveals it.")
        parent_id = entry["parent"]
        if parent_id and len(after.ids.get(parent_id, [])) == 1:
            if not target_contains(after.ids[parent_id][0], target, after):
                issue("errors", "wrong_parent_target", f"Child entry {ident!r} lands outside parent target {parent_id!r}.")

    headings = after.headings
    for previous, heading in zip(headings, headings[1:]):
        if rank(heading) > rank(previous) + 1:
            issue("errors", "heading_hierarchy", f"Heading jumps from level {rank(previous)} to {rank(heading)}: {heading.text()!r}.")
    owner_headings = {}
    for heading in headings:
        owner = next((n for n in heading.ancestors() if n.tag in OWNERS), None)
        if owner is not None:
            owner_headings.setdefault(owner, heading)
    for heading in headings:
        for owner in heading.ancestors():
            outer = owner_headings.get(owner)
            if outer is not None and outer is not heading and outer.order < heading.order:
                inner_owner = next((n for n in heading.ancestors() if n.tag in OWNERS), None)
                if inner_owner is not owner and rank(heading) <= rank(outer):
                    issue("errors", "heading_hierarchy", f"Nested heading {heading.text()!r} (level {rank(heading)}) is not below containing heading {outer.text()!r} (level {rank(outer)}).")

    if mapping is None:
        mapping = {"entries": {}}
    if not isinstance(mapping, dict) or set(mapping) != {"entries"} or not isinstance(mapping["entries"], dict):
        issue("errors", "invalid_mapping", "Mapping must be an object containing only an entries object.")
        return finish()
    changes = mapping["entries"]
    valid_changes = {}
    for ident, change in changes.items():
        valid = (ident in old_by_id and isinstance(change, dict)
                 and not (set(change) - {"to", "reason", "allow_reparent"})
                 and "to" in change
                 and (change["to"] is None or isinstance(change["to"], str) and bool(change["to"]))
                 and isinstance(change.get("reason"), str) and bool(change["reason"].strip())
                 and ("allow_reparent" not in change or isinstance(change["allow_reparent"], bool)))
        if not valid:
            issue("errors", "invalid_mapping", f"Invalid mapping for {ident!r}; require an existing old target, to, nonempty reason, and optional boolean allow_reparent.")
        else:
            valid_changes[ident] = change
    destination_sources = defaultdict(list)
    for old in old_entries:
        ident = old["target"]
        change = valid_changes.get(ident, {})
        destination = change.get("to", ident)
        result = {"from": ident, "to": destination, "reason": change.get("reason"),
                  "action": "retire" if destination is None else "preserve" if destination == ident else "remap"}
        report["mapping_results"].append(result)
        if destination is None:
            issue("review_required", "retired_entry", f"Retired {ident!r}: {change['reason']}. Confirm this lookup need is actually out of scope.")
            continue
        destination_sources[destination].append(ident)
        if destination not in new_by_id:
            issue("errors", "missing_entry", f"Old entry {ident!r} has no navigation entry for destination {destination!r}; keeping its ID alone is insufficient.")
            continue
        current = new_by_id[destination]
        if destination != ident:
            issue("review_required", "remapped_entry", f"Mapped {ident!r} to {destination!r}: {change['reason']}. Verify equivalent lookup scope.")
        old_parent = old["parent"]
        expected_parent = valid_changes.get(old_parent, {}).get("to", old_parent)
        hierarchy_changed = current["depth"] < old["depth"] or current["parent"] != expected_parent
        if hierarchy_changed:
            detail = f"{ident!r}: depth/parent {old['depth']}/{old_parent!r} -> {current['depth']}/{current['parent']!r}; expected parent {expected_parent!r}."
            if change.get("allow_reparent"):
                issue("review_required", "reparented_entry", detail + " Reason: " + change["reason"])
            else:
                code = "hierarchy_flattened" if current["depth"] < old["depth"] else "parent_changed"
                issue("errors", code, detail + " An intentional hierarchy change needs allow_reparent and a specific reason.")
        if current["label"] != old["label"]:
            issue("review_required", "label_changed", f"Entry {ident!r} label changed: {old['label']!r} -> {current['label']!r}; verify it still identifies the lookup need.")
        if len(before.ids.get(ident, [])) == len(after.ids.get(destination, [])) == 1:
            old_title = title(before.ids[ident][0], before)
            new_title = title(after.ids[destination][0], after)
            if old_title != new_title:
                issue("review_required", "target_title_changed", f"Landing title for {ident!r} changed: {old_title!r} -> {new_title!r}; inspect content scope.")
    for destination, sources in destination_sources.items():
        if len(set(sources)) > 1:
            issue("review_required", "merged_entries", f"Multiple old entries {sources!r} now share {destination!r}; verify that distinct lookup tasks were not collapsed.")
    return finish()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--mapping", type=Path)
    parser.add_argument("--before-nav", metavar="ID")
    parser.add_argument("--after-nav", metavar="ID")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.report:
            for source in [args.before, args.after, *([args.mapping] if args.mapping else [])]:
                if (args.report.resolve() == source.resolve()
                        or args.report.exists() and source.exists() and args.report.samefile(source)):
                    raise ValueError("Report must not overwrite an input file: " + str(source))
        mapping = json.loads(args.mapping.read_text(encoding="utf-8")) if args.mapping else None
        result = audit(args.before.read_text(encoding="utf-8"), args.after.read_text(encoding="utf-8"),
                       mapping, args.before_nav, args.after_nav)
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.report:
            args.report.write_text(rendered, encoding="utf-8")
        print(rendered, end="")
        return {"pass": 0, "fail": 1, "review": 2}[result["status"]]
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "review", "errors": [], "review_required": [
            {"code": "input_error", "detail": str(error)}], "browser_render_verified": False},
            ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
