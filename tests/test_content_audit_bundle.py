# SPDX-License-Identifier: MPL-2.0
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch

import test_discover_bundle

m = test_discover_bundle.m


class ContentAuditBundleTests(unittest.TestCase):
    setUp = test_discover_bundle.DiscoverBundleTests.setUp
    make_source = test_discover_bundle.DiscoverBundleTests.make_source
    write_profile = test_discover_bundle.DiscoverBundleTests.write_profile
    snapshot = test_discover_bundle.DiscoverBundleTests.snapshot
    names = test_discover_bundle.DiscoverBundleTests.names
    expanded_source = test_discover_bundle.DiscoverBundleTests.expanded_source
    sources = test_discover_bundle.DiscoverBundleTests.sources
    audit_path = '.agents/skills/content-audit/SKILL.md'

    def packages(self):
        five, six = self.sources()
        seven = self.base / 'seven'
        shutil.copytree(six, seven)
        audit = seven / 'skills/content-audit/SKILL.md'
        audit.parent.mkdir()
        audit.write_text('content audit')
        path = seven / 'package-manifest.json'
        manifest = json.loads(path.read_text())
        manifest['files'][audit.relative_to(seven).as_posix()] = m.sha(audit)
        path.write_text(json.dumps(manifest))
        return five, six, seven

    def test_upgrade_repeat_and_rollback_preserve_each_older_bundle(self):
        five, six, seven = self.packages()
        for relative in ('pages/article.md', 'evidence/existing.md', '.agents/skills/local/SKILL.md'):
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('project-owned file')
        for older in (self.source, five, six):
            with self.subTest(older=older.name):
                m.install(self.project, older)
                before = self.snapshot()
                m.install(self.project, seven)
                m.check(self.project)
                self.assertEqual('content audit', (self.project / self.audit_path).read_text())
                stamps = {name: (self.project / name).stat().st_mtime_ns for name in self.snapshot()}
                self.assertEqual('unchanged', m.install(self.project, seven))
                self.assertEqual(stamps, {name: (self.project / name).stat().st_mtime_ns for name in self.snapshot()})
                m.install(self.project, older)
                self.assertEqual(before, self.snapshot())

    def test_adoption_and_local_edit_protection(self):
        _, six, seven = self.packages()
        m.install(self.project, six)
        audit = self.project / self.audit_path
        audit.parent.mkdir()
        audit.write_text('unmanaged audit')
        before = self.snapshot()
        with self.assertRaisesRegex(m.Invalid, 'adopt-manifest'):
            m.install(self.project, seven)
        self.assertEqual(before, self.snapshot())
        adoption = self.base / 'adoption.json'
        adoption.write_text(json.dumps({'files': {self.audit_path: m.sha(audit)}}))
        m.install(self.project, seven, adoption)
        audit.write_text('local edit')
        edited = self.snapshot()
        with self.assertRaisesRegex(m.Invalid, 'Local skill changes'):
            m.install(self.project, six)
        self.assertEqual(edited, self.snapshot())

    def test_format_four_validates_backup_before_recovery(self):
        _, six, seven = self.packages()
        m.install(self.project, six)
        before = self.snapshot()
        lock = self.project / m.LOCK
        replace = m.os.replace

        def fail_lock(src, dst):
            if Path(dst) == lock:
                raise OSError('lock write interrupted')
            return replace(src, dst)

        with patch.object(m.os, 'replace', side_effect=fail_lock):
            with patch.object(m, '_recover', side_effect=OSError('recovery interrupted')):
                with self.assertRaisesRegex(OSError, 'recovery interrupted'):
                    m.install(self.project, seven)
        journal = json.loads((self.project / m.JOURNAL).read_text())
        self.assertEqual(4, journal['schema_version'])
        self.assertEqual(8, len(journal['entries']))
        self.assertEqual({'kind': 'absent'}, journal['entries'][6])
        self.assertTrue((self.project / self.audit_path).is_file())
        saved_lock = self.project / journal['backup'] / '7'
        saved = saved_lock.read_bytes()
        for damage in (b'damaged backup', None):
            if damage is None:
                saved_lock.unlink()
            else:
                saved_lock.write_bytes(damage)
            damaged = self.snapshot()
            with self.assertRaises(m.Invalid):
                m.recover(self.project)
            self.assertEqual(damaged, self.snapshot())
            saved_lock.write_bytes(saved)
        self.assertEqual('restored', m.recover(self.project))
        self.assertEqual(before, self.snapshot())
        m.check(self.project)
