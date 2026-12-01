"""Evidence packets are deliberate, bounded and private."""
import json
import os
from pathlib import Path
import tempfile
import unittest

import collaboration_store as store


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()

    def test_exclusive_atomic_storage_and_case_identifiers(self):
        path = self.root / 'private' / 'record.json'
        store.write(path, {'one': 1}, exclusive=True)
        with self.assertRaises(ValueError):
            store.write(path, {'two': 2}, exclusive=True)
        self.assertEqual(store.read(path), {'one': 1})
        store.write(path, {'two': 2})
        self.assertEqual(store.read(path), {'two': 2})
        if os.name != 'nt':
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        with self.assertRaises(ValueError):
            store.case_path(self.root, '../escape')

    def test_snapshot_records_only_selected_files_and_detects_source_change(self):
        (self.root / 'a.py').write_text('x = 1\n')
        (self.root / 'private.txt').write_text('not selected')
        one = store.snapshot(self.root, ['a.py'])
        self.assertEqual(set(one['files']), {'a.py'})
        (self.root / 'a.py').write_text('x = 2\n')
        self.assertNotEqual(store.digest(one), store.digest(store.snapshot(self.root, ['a.py'])))

    def test_secret_content_binary_oversize_and_symlink_denied(self):
        path = self.root / 'notes.txt'
        for content in ('Bearer abcdefghijklmnop12345', 'a\0b', 'x' * 65537):
            path.write_text(content)
            with self.assertRaises(ValueError):
                store.text_file(path)
        if os.name != 'nt':
            link = self.root / 'linked'; link.symlink_to(path)
            with self.assertRaises(ValueError):
                store.snapshot(self.root, ['linked'])

    def test_lock_refuses_concurrent_update_and_cleans_up(self):
        with store.lock(self.root, 'case'):
            with self.assertRaises(ValueError):
                with store.lock(self.root, 'case'):
                    self.fail('Concurrent case mutation was allowed')
        self.assertFalse((self.root / 'case.lock').exists())

    def test_superseded_lessons_are_not_recalled(self):
        first, second = 'a' * 32, 'b' * 32
        store.write(store.lesson_path(self.root, first), {'id': first, 'title': 'old'})
        store.write(store.lesson_path(self.root, second), {'id': second, 'title': 'current', 'supersedes': first})
        self.assertEqual([r['id'] for r in store.lessons(self.root)], [second])


if __name__ == '__main__':
    unittest.main()
