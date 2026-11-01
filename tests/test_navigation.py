"""Behavioral regressions for navigation preservation; uses only temporary HTML."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_navigation.py"
spec = importlib.util.spec_from_file_location("audit_navigation", SCRIPT)
guard = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = guard
spec.loader.exec_module(guard)


def page(navigation, body):
    return '<!doctype html><html lang="zh"><body><h1>指南</h1>' + navigation + body + '</body></html>'


LEARN_NAV = '<li><a href="#learn">学习</a><ol><li><a href="#concept">概念</a></li></ol></li>'
TRADE_NAV = '<li><a href="#trade">交易</a><ol><li><a href="#deposit">充值</a></li></ol></li>'
NAV = '<nav id="contents"><ol>' + LEARN_NAV + TRADE_NAV + '</ol></nav>'
CONCEPT = '<article id="concept"><h3>概念</h3><p>解释资产与账户的区别。</p></article>'
DEPOSIT = '<article id="deposit"><h3>充值</h3><p>按账户支持的通道核对入账。</p></article>'
BODY = ('<section id="learn"><h2>学习</h2>' + CONCEPT + '</section>'
        '<section id="trade"><h2>交易</h2>' + DEPOSIT + '</section>')
BASE = page(NAV, BODY)


class NavigationRegressionTests(unittest.TestCase):
    def result(self, after, before=BASE, **kwargs):
        result = guard.audit(before, after, **kwargs)
        self.assertIn(result['status'], {'pass', 'fail', 'review'})
        self.assertIs(result['browser_render_verified'], False)
        return result

    def assert_failure(self, result, code=None):
        self.assertEqual(result['status'], 'fail', result)
        self.assertTrue(result['errors'], result)
        if code:
            self.assertIn(code, {e['code'] for e in result['errors']}, result)

    def assert_review(self, result):
        self.assertEqual(result['status'], 'review', result)
        self.assertTrue(result['review_required'], result)

    def test_unchanged_document_preserves_parent_child_entries(self):
        result = self.result(BASE)
        self.assertEqual(result['status'], 'pass', result)
        entries = {entry['target']: entry for entry in result['after_entries']}
        self.assertEqual(set(entries), {'learn', 'concept', 'trade', 'deposit'})
        self.assertEqual(entries['concept']['depth'], 2)
        self.assertEqual(entries['concept']['parent'], 'learn')
        self.assertEqual(entries['deposit']['parent'], 'trade')

    def test_reordering_complete_chapters_is_allowed(self):
        nav = '<nav id="contents"><ol>' + TRADE_NAV + LEARN_NAV + '</ol></nav>'
        self.assertEqual(self.result(page(nav, BODY))['status'], 'pass')

    def test_removed_child_entry_fails_even_when_content_and_id_remain(self):
        after = BASE.replace('<li><a href="#concept">概念</a></li>', '')
        self.assertIn('id="concept"', after)
        self.assert_failure(self.result(after), 'missing_entry')

    def test_empty_legacy_alias_does_not_replace_real_destination(self):
        body = BODY.replace(CONCEPT, '<span id="concept"></span><article><h3>概念</h3><p>正文仍在。</p></article>')
        self.assert_failure(self.result(page(NAV, body)), 'empty_target')

    def test_accessible_label_does_not_turn_empty_alias_into_content(self):
        for label in ['aria-label="概念"', 'aria-labelledby="actual-heading"']:
            with self.subTest(label=label):
                body = BODY.replace(CONCEPT, '<span id="concept" ' + label + '></span>'
                                    '<article><h3 id="actual-heading">概念</h3><p>正文仍在。</p></article>')
                self.assert_failure(self.result(page(NAV, body)), 'empty_target')

    def test_flattening_child_navigation_fails(self):
        nav = ('<nav><a href="#learn">学习</a><a href="#concept">概念</a>'
               '<a href="#trade">交易</a><a href="#deposit">充值</a></nav>')
        self.assert_failure(self.result(page(nav, BODY)), 'hierarchy_flattened')

    def test_moving_child_to_wrong_navigation_parent_fails(self):
        nav = ('<nav><ol><li><a href="#learn">学习</a></li>'
               '<li><a href="#trade">交易</a><ol><li><a href="#concept">概念</a></li>'
               '<li><a href="#deposit">充值</a></li></ol></li></ol></nav>')
        self.assert_failure(self.result(page(nav, BODY)), 'parent_changed')

    def test_destination_moved_outside_its_navigation_parent_fails(self):
        body = ('<section id="learn"><h2>学习</h2><p>概要。</p></section>'
                '<section id="trade"><h2>交易</h2>' + CONCEPT + DEPOSIT + '</section>')
        self.assert_failure(self.result(page(NAV, body)), 'wrong_parent_target')

    def test_heading_targets_have_a_range_until_next_peer_heading(self):
        body = ('<h2 id="learn">学习</h2><h3 id="concept">概念</h3><p>说明。</p>'
                '<h2 id="trade">交易</h2><h3 id="deposit">充值</h3><p>说明。</p>')
        document = page(NAV, body)
        self.assertEqual(self.result(document, before=document)['status'], 'pass')
        wrong_body = ('<h2 id="learn">学习</h2><p>说明。</p><h2 id="trade">交易</h2>'
                      '<h3 id="concept">概念</h3><p>说明。</p><h3 id="deposit">充值</h3><p>说明。</p>')
        self.assert_failure(self.result(page(NAV, wrong_body), before=document), 'wrong_parent_target')

    def test_reasoned_rename_is_review_not_automatic_acceptance(self):
        after = BASE.replace('concept', 'basics')
        mapping = {'entries': {'concept': {'to': 'basics', 'reason': '概念条目改名，内容仍在同一小节。'}}}
        result = self.result(after, mapping=mapping)
        self.assert_review(result)
        self.assertFalse(result['errors'], result)
        self.assertTrue(result['mapping_results'])

    def test_rename_without_reason_fails(self):
        mapping = {'entries': {'concept': {'to': 'basics'}}}
        self.assert_failure(self.result(BASE.replace('concept', 'basics'), mapping=mapping), 'invalid_mapping')

    def test_explicit_parent_change_still_requires_review(self):
        nav = ('<nav><ol><li><a href="#learn">学习</a></li>'
               '<li><a href="#trade">交易</a><ol><li><a href="#concept">概念</a></li>'
               '<li><a href="#deposit">充值</a></li></ol></li></ol></nav>')
        body = ('<section id="learn"><h2>学习</h2><p>概要。</p></section>'
                '<section id="trade"><h2>交易</h2>' + CONCEPT + DEPOSIT + '</section>')
        mapping = {'entries': {'concept': {'to': 'concept', 'allow_reparent': True,
                                          'reason': '概念条目归入交易章节，保留直接入口。'}}}
        self.assert_review(self.result(page(nav, body), mapping=mapping))

    def test_reason_alone_does_not_waive_parent_change(self):
        nav = ('<nav><ol><li><a href="#learn">学习</a></li>'
               '<li><a href="#trade">交易</a><ol><li><a href="#concept">概念</a></li>'
               '<li><a href="#deposit">充值</a></li></ol></li></ol></nav>')
        body = ('<section id="learn"><h2>学习</h2><p>概要。</p></section>'
                '<section id="trade"><h2>交易</h2>' + CONCEPT + DEPOSIT + '</section>')
        mapping = {'entries': {'concept': {'to': 'concept', 'reason': '移动位置。'}}}
        self.assert_failure(self.result(page(nav, body), mapping=mapping), 'parent_changed')

    def test_many_to_one_merge_remains_a_manual_semantic_review(self):
        before = page('<nav><ol><li><a href="#topic">主题</a><ol><li><a href="#a">A</a></li>'
                      '<li><a href="#b">B</a></li></ol></li></ol></nav>',
                      '<section id="topic"><h2>主题</h2><h3 id="a">A</h3><p>A说明。</p>'
                      '<h3 id="b">B</h3><p>B说明。</p></section>')
        after = page('<nav><ol><li><a href="#topic">主题</a><ol><li><a href="#merged">合并项</a></li>'
                     '</ol></li></ol></nav>',
                     '<section id="topic"><h2>主题</h2><h3 id="merged">合并项</h3><p>A与B的说明。</p></section>')
        mapping = {'entries': {'a': {'to': 'merged', 'reason': '同一用途，说明合并。'},
                               'b': {'to': 'merged', 'reason': '同一用途，说明合并。'}}}
        self.assert_review(self.result(after, before=before, mapping=mapping))

    def test_reasoned_retirement_is_review(self):
        after = BASE.replace('<li><a href="#concept">概念</a></li>', '').replace(CONCEPT, '')
        mapping = {'entries': {'concept': {'to': None, 'reason': '用户缩小范围，不再包含概念章节。'}}}
        self.assert_review(self.result(after, mapping=mapping))

    def test_no_navigation_is_unverified_not_pass(self):
        self.assert_review(self.result(page('', BODY)))

    def test_multiple_candidate_navigations_need_selection(self):
        extra = '<nav id="secondary"><a href="#trade">交易</a></nav>'
        after = page(NAV + extra, BODY)
        self.assert_review(self.result(after))
        self.assertEqual(self.result(after, after_nav='contents')['status'], 'pass')

    def test_explicit_container_supports_non_nav_directory(self):
        after = BASE.replace('<nav id="contents">', '<div id="contents">').replace('</nav>', '</div>')
        self.assertEqual(self.result(after, after_nav='contents')['status'], 'pass')

    def test_closed_details_destination_requires_interaction_review(self):
        body = BODY.replace(CONCEPT, '<details><summary>查看概念</summary>' + CONCEPT + '</details>')
        self.assert_review(self.result(page(NAV, body)))

    def test_open_details_has_no_automatic_visibility_block(self):
        body = BODY.replace(CONCEPT, '<details open><summary>查看概念</summary>' + CONCEPT + '</details>')
        self.assertEqual(self.result(page(NAV, body))['status'], 'pass')

    def test_hidden_target_requires_visibility_review(self):
        for attribute in ['hidden', 'aria-hidden="true"']:
            with self.subTest(attribute=attribute):
                after = BASE.replace('<article id="concept">', '<article id="concept" ' + attribute + '>')
                self.assert_review(self.result(after))

    def test_hidden_or_collapsed_directory_needs_reachability_review(self):
        variants = [
            BASE.replace('<nav id="contents">', '<nav id="contents" hidden>'),
            BASE.replace('<nav id="contents">', '<nav id="contents" aria-hidden="true">'),
            BASE.replace('<a href="#concept">', '<a href="#concept" hidden>'),
            page('<details><summary>目录</summary>' + NAV + '</details>', BODY),
        ]
        for after in variants:
            with self.subTest(navigation=after[:180]):
                self.assert_review(self.result(after))

    def test_new_directory_link_must_resolve(self):
        after = BASE.replace('</nav>', '<a href="#missing">新条目</a></nav>')
        self.assert_failure(self.result(after), 'missing_target')

    def test_duplicate_destination_ids_fail(self):
        self.assert_failure(self.result(BASE.replace('</body>', '<h2 id="concept">重复</h2></body>')), 'duplicate_id')

    def test_step_figure_cannot_be_peer_of_its_own_step_heading(self):
        nested = '<article id="concept"><h3>概念</h3><figure><h3>步骤内图题</h3><p>图解。</p></figure></article>'
        self.assert_failure(self.result(page(NAV, BODY.replace(CONCEPT, nested))), 'heading_hierarchy')

    def test_correctly_nested_figure_heading_is_allowed(self):
        nested = '<article id="concept"><h3>概念</h3><figure><h4>步骤内图题</h4><p>图解。</p></figure></article>'
        self.assertEqual(self.result(page(NAV, BODY.replace(CONCEPT, nested)))['status'], 'pass')

    def test_heading_level_skip_fails(self):
        self.assert_failure(self.result(BASE.replace('<h3>概念</h3>', '<h4>概念</h4>')), 'heading_hierarchy')

    def test_unicode_fragment_is_decoded(self):
        after = BASE.replace('id="concept"', 'id="概念"').replace('href="#concept"', 'href="#%E6%A6%82%E5%BF%B5"')
        self.assertEqual(self.result(after, before=after)['status'], 'pass')

    def test_malformed_or_unknown_mapping_cannot_silently_pass(self):
        bad_maps = [[], {'entries': []}, {'entries': {'concept': 'basics'}},
                    {'entries': {'no-such-entry': {'to': 'concept', 'reason': '不存在的源。'}}}]
        for mapping in bad_maps:
            with self.subTest(mapping=mapping):
                result = self.result(BASE, mapping=mapping)
                self.assertNotEqual(result['status'], 'pass', result)
                self.assertTrue(result['errors'] or result['review_required'], result)

    def test_cli_exit_codes_report_and_source_immutability(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before, after, report = root / 'before.html', root / 'after.html', root / 'report.json'
            before.write_text(BASE, encoding='utf-8')
            variants = [
                (BASE, 0, 'pass'),
                (BASE.replace('<li><a href="#concept">概念</a></li>', ''), 1, 'fail'),
                (page('', BODY), 2, 'review'),
            ]
            for content, code, status in variants:
                with self.subTest(status=status):
                    after.write_text(content, encoding='utf-8')
                    run = subprocess.run([sys.executable, str(SCRIPT), str(before), str(after), '--report', str(report)],
                                         capture_output=True, text=True, check=False)
                    self.assertEqual(run.returncode, code, run.stdout + run.stderr)
                    self.assertEqual(json.loads(report.read_text(encoding='utf-8'))['status'], status)
                    self.assertEqual(before.read_text(encoding='utf-8'), BASE)
                    self.assertEqual(after.read_text(encoding='utf-8'), content)

    def test_report_cannot_overwrite_source_even_through_symlink(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before, after = root / 'before.html', root / 'after.html'
            before.write_text(BASE, encoding='utf-8')
            after.write_text(BASE, encoding='utf-8')
            alias = root / 'alias.json'
            alias.symlink_to(before)
            for report in [before, after, alias]:
                with self.subTest(report=report.name):
                    before.write_text(BASE, encoding='utf-8')
                    after.write_text(BASE, encoding='utf-8')
                    run = subprocess.run([sys.executable, str(SCRIPT), str(before), str(after), '--report', str(report)],
                                         capture_output=True, text=True, check=False)
                    self.assertNotEqual(run.returncode, 0, run.stdout + run.stderr)
                    self.assertEqual(before.read_text(encoding='utf-8'), BASE)
                    self.assertEqual(after.read_text(encoding='utf-8'), BASE)

    def test_report_cannot_overwrite_mapping_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before, after, mapping = root / 'before.html', root / 'after.html', root / 'mapping.json'
            before.write_text(BASE, encoding='utf-8')
            after.write_text(BASE, encoding='utf-8')
            mapping_text = '{"entries": {}}'
            mapping.write_text(mapping_text, encoding='utf-8')
            run = subprocess.run([sys.executable, str(SCRIPT), str(before), str(after), '--mapping', str(mapping),
                                  '--report', str(mapping)], capture_output=True, text=True, check=False)
            self.assertNotEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(mapping.read_text(encoding='utf-8'), mapping_text)


if __name__ == '__main__':
    unittest.main()
