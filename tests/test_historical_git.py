"""Historical captures keep exact inputs across rewritten commit identities."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.historical_git import ARCHIVE_ENV, git_context, historical_bytes, historical_tree


class HistoricalGitTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name)
        self.original, self.clean = self.base/'original', self.base/'clean'
        self.original.mkdir(); self.clean.mkdir()
        for root in (self.original, self.clean):
            self.git(root, 'init', '-q')
            self.git(root, 'config', 'user.name', 'Archive test')
            self.git(root, 'config', 'user.email', 'archive@example.invalid')
            (root/'retained.bin').write_bytes(b'\x00retained exact pixels\xff')
        (self.original/'archived.bin').write_bytes(b'original historical-only picture')
        self.old = self.commit(self.original, 'Original')
        self.new = self.commit(self.clean, 'Rewritten')
        self.mapping = self.base/'commit-map.tsv'
        self.mapping.write_text('old new\n'+self.old+' '+self.new+'\n')
        self.env = patch.dict(os.environ, {ARCHIVE_ENV: ''})
        self.env.start(); self.addCleanup(self.env.stop)

    def git(self, root, *args):
        return subprocess.check_output(['git', *args], cwd=root, stderr=subprocess.PIPE).decode().strip()

    def commit(self, root, message):
        self.git(root, 'add', '.')
        self.git(root, 'commit', '-qm', message)
        return self.git(root, 'rev-parse', 'HEAD')

    def read(self, revision, path, root=None):
        return historical_bytes(revision, path, root=root or self.clean, commit_map=self.mapping)

    def test_original_available_revision_keeps_exact_original_input(self):
        self.assertEqual(self.read(self.old, 'archived.bin', self.original),
                         b'original historical-only picture')

    def test_missing_old_commit_reads_byte_identical_input_from_mapped_history(self):
        self.assertEqual(self.read(self.old, 'retained.bin'), b'\x00retained exact pixels\xff')
        self.assertEqual(git_context(self.old, root=self.clean, commit_map=self.mapping)[1], self.new)

    def test_unambiguous_abbreviated_revision_and_tree_resolve(self):
        tree = historical_tree(self.old[:12], ['retained.bin'], root=self.clean, commit_map=self.mapping)
        self.assertIn('retained.bin', tree)

    def test_removed_media_requires_original_archive_instead_of_substituting_pixels(self):
        with self.assertRaisesRegex(FileNotFoundError, ARCHIVE_ENV):
            self.read(self.old, 'archived.bin')

    def test_explicit_archive_recovers_exact_removed_media(self):
        with patch.dict(os.environ, {ARCHIVE_ENV: str(self.original/'.git')}):
            self.assertEqual(self.read(self.old, 'archived.bin'), b'original historical-only picture')

    def test_unknown_revision_reports_recovery_instructions(self):
        with self.assertRaisesRegex(ValueError, 'history_media_rewrite/README.md'):
            self.read('a'*40, 'retained.bin')

    def test_bad_explicit_archive_does_not_silently_read_another_repository(self):
        with patch.dict(os.environ, {ARCHIVE_ENV: str(self.base/'missing')}):
            with self.assertRaisesRegex(ValueError, 'Historical revision'):
                self.read(self.new, 'retained.bin')
