"""The three-reviewer acceptance gate must reject plausible unsafe submissions."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import check_frozen_material_study as gate


class MaterialStudyReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        source = self.root / 'source.txt';source.write_text('frozen source')
        image = self.root / 'saved_scene_coast_moonlit.png'
        image.write_bytes(b'captured reproduction fixture')
        proof = {'candidate_id': 'test-candidate', 'blend_sha256': 'test-blend',
                 'rendered_files': {'coast_moonlit.png': 'raw-proof-hash'}}
        reproduction = {'candidate_id': 'test-candidate', 'blend_sha256': 'test-blend',
                        'render': image.name,
                        'render_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
                        'reference_raw_coast_sha256': 'raw-proof-hash',
                        'pass': True, 'default_scene_reproduces_raw_coast_moonlit_exactly': True}
        (self.root / 'raw_proof_report.json').write_text(json.dumps(proof))
        (self.root / 'saved_scene_reproduction.json').write_text(json.dumps(reproduction))
        self.freeze = {'candidate_id': 'test-candidate', 'creator_id': 'test-author',
                       'files': [{'path': p.name, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
                                 for p in [source,image,self.root/'raw_proof_report.json',
                                           self.root/'saved_scene_reproduction.json']]}
        frozen = self.root / 'freeze.json';frozen.write_text(json.dumps(self.freeze))
        digest = hashlib.sha256(frozen.read_bytes()).hexdigest()
        self.reports = []
        for number in range(1, 4):
            self.reports.append({'reviewer_id': f'test-reviewer-{number}',
                                 'candidate_id': 'test-candidate', 'frozen_manifest_sha256': digest,
                                 'scores': {'silhouette': 30, 'forms': 25, 'materials': 18,
                                            'lighting': 14, 'detail': 9},
                                 'total': 96, 'decision': 'PASS', 'blockers': []})

    def run_gate(self):
        for number, report in enumerate(self.reports, 1):
            (self.root / f'reviewer_{number}.json').write_text(json.dumps(report))
        with patch.object(gate, 'ROOT', self.root), patch.object(gate, 'REVIEW', self.root):
            with contextlib.redirect_stdout(io.StringIO()):gate.check()

    def test_three_valid_independent_reports_pass(self):
        self.run_gate()

    def test_all_category_minimums_pass_the_reduced_total_threshold(self):
        for report in self.reports:
            report['scores'] = {'silhouette': 29, 'forms': 24, 'materials': 18,
                                'lighting': 14, 'detail': 9}
            report['total'] = 94
        self.run_gate()

    def test_95_point_review_can_pass_with_two_perfect_reviews(self):
        self.reports[0]['scores']['silhouette'] = 29
        self.reports[0]['total'] = 95
        for report in self.reports[1:]:
            report['scores'].update(materials=20, lighting=15, detail=10)
            report['total'] = 100
        self.run_gate()

    def test_frozen_historical_threshold_is_not_retroactively_lowered(self):
        self.freeze['review_protocol'] = 'Three independent reviewers; each >=96, all floors.'
        self.reports[0]['scores']['silhouette'] = 29
        self.reports[0]['total'] = 95
        self.refreeze_changed_fixture()
        with self.assertRaises(AssertionError):self.run_gate()
        self.freeze['review_protocol'] = {'overall_minimum': 93}
        self.refreeze_changed_fixture()
        self.run_gate()

    def refreeze_changed_fixture(self):
        for item in self.freeze['files']:
            item['sha256'] = hashlib.sha256((self.root/item['path']).read_bytes()).hexdigest()
        frozen = self.root/'freeze.json';frozen.write_text(json.dumps(self.freeze))
        for report in self.reports:
            report['frozen_manifest_sha256'] = hashlib.sha256(frozen.read_bytes()).hexdigest()

    def test_stale_reproduction_blocks_even_an_internally_hashed_package(self):
        # R20 hashed an old PNG correctly, while its reproduction report named
        # a newer PNG hash. File-list integrity alone must not approve that.
        (self.root/'saved_scene_coast_moonlit.png').write_bytes(b'stale earlier capture')
        self.refreeze_changed_fixture()
        with self.assertRaisesRegex(AssertionError,'contradicts its report'):
            self.run_gate()

    def test_reproduction_cannot_name_a_different_raw_proof(self):
        path=self.root/'saved_scene_reproduction.json';report=json.loads(path.read_text())
        report['reference_raw_coast_sha256']='another-render';path.write_text(json.dumps(report))
        self.refreeze_changed_fixture()
        with self.assertRaisesRegex(AssertionError,'different raw coast proof'):
            self.run_gate()

    def test_high_scores_cannot_average_away_one_failure(self):
        self.reports[0]['scores'] = {'silhouette': 29, 'forms': 24, 'materials': 18,
                                    'lighting': 13, 'detail': 8}
        self.reports[0]['total'] = 92
        for report in self.reports[1:]:
            report['scores'].update(materials=20, lighting=15, detail=10)
            report['total'] = 100
        with self.assertRaises(AssertionError):self.run_gate()

    def test_changed_source_blocks_even_three_perfect_reports(self):
        (self.root / 'source.txt').write_text('changed after review')
        with self.assertRaises(AssertionError):self.run_gate()

    def test_high_total_cannot_waive_a_category_floor(self):
        self.reports[0]['scores'].update(materials=17, lighting=15, detail=10)
        self.reports[0]['total'] = 97
        with self.assertRaises(AssertionError):self.run_gate()

    def test_numeric_pass_cannot_override_an_incomplete_decision(self):
        self.reports[0]['decision'] = 'INCOMPLETE'
        with self.assertRaises(AssertionError):self.run_gate()

    def test_creator_or_duplicate_reviewer_cannot_count_as_three(self):
        self.reports[0]['reviewer_id'] = 'test-author'
        with self.assertRaises(AssertionError):self.run_gate()
        self.reports[0]['reviewer_id'] = self.reports[1]['reviewer_id']
        with self.assertRaises(AssertionError):self.run_gate()

    def test_other_candidate_or_unresolved_blocker_cannot_pass(self):
        self.reports[0]['candidate_id'] = 'previous-candidate'
        with self.assertRaises(AssertionError):self.run_gate()
        self.reports[0]['candidate_id'] = 'test-candidate'
        self.reports[0]['blockers'] = ['missing required view']
        with self.assertRaises(AssertionError):self.run_gate()


if __name__ == '__main__':unittest.main()
