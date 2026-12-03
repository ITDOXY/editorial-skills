# SPDX-License-Identifier: MPL-2.0
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch

import test_scenario_bundle

m = test_scenario_bundle.m


class DiscoverBundleTests(unittest.TestCase):
    setUp = test_scenario_bundle.ScenarioBundleTests.setUp
    make_source = test_scenario_bundle.ScenarioBundleTests.make_source
    write_profile = test_scenario_bundle.ScenarioBundleTests.write_profile
    snapshot = test_scenario_bundle.ScenarioBundleTests.snapshot
    names = test_scenario_bundle.ScenarioBundleTests.names
    expanded_source = test_scenario_bundle.ScenarioBundleTests.expanded_source

    def sources(self):
        five = self.expanded_source()
        six = self.base / 'six'
        shutil.copytree(five, six)
        discover = six / 'skills/discover-topics'
        discover.mkdir()
        (discover / 'SKILL.md').write_text('discover topics')
        manifest_path = six / 'package-manifest.json'
        manifest = json.loads(manifest_path.read_text())
        manifest['version'] = '0.3.0-test'
        manifest['files']['skills/discover-topics/SKILL.md'] = m.sha(discover / 'SKILL.md')
        manifest_path.write_text(json.dumps(manifest))
        return five, six

    def test_upgrade_repeat_and_rollback_to_both_older_bundles(self):
        five, six = self.sources()
        (self.project / 'pages/article.md').write_text('existing publication')
        (self.project / 'evidence/existing.md').write_text('existing dossier')
        unrelated = self.project / '.agents/skills/other/SKILL.md'
        unrelated.parent.mkdir(parents=True)
        unrelated.write_text('unmanaged skill')
        lock = self.project / m.LOCK
        for older in (self.source, five):
            with self.subTest(older=older.name):
                m.install(self.project, older)
                before = self.snapshot()
                m.install(self.project, six)
                m.check(self.project)
                self.assertIn('.agents/skills/discover-topics/SKILL.md',
                              json.loads(lock.read_text())['files'])
                stamps = {name: (self.project / name).stat().st_mtime_ns
                          for name in self.snapshot()}
                self.assertEqual('unchanged', m.install(self.project, six))
                self.assertEqual(stamps, {name: (self.project / name).stat().st_mtime_ns
                                          for name in self.snapshot()})
                m.install(self.project, older)
                self.assertEqual(before, self.snapshot())

    def test_existing_discover_skill_needs_exact_adoption_and_edits_block_rollback(self):
        five, six = self.sources()
        m.install(self.project, five)
        relative = '.agents/skills/discover-topics/SKILL.md'
        local = self.project / relative
        local.parent.mkdir()
        local.write_text('local copy')
        before = self.snapshot()
        with self.assertRaisesRegex(m.Invalid, 'adopt-manifest'):
            m.install(self.project, six)
        self.assertEqual(before, self.snapshot())
        adoption = self.base / 'adopt.json'
        adoption.write_text(json.dumps({'files': {relative: '0' * 64}}))
        with self.assertRaisesRegex(m.Invalid, 'does not match'):
            m.install(self.project, six, adoption)
        self.assertEqual(before, self.snapshot())
        adoption.write_text(json.dumps({'files': {relative: m.sha(local)}}))
        m.install(self.project, six, adoption)
        local.write_text('local edit')
        before_rollback = self.snapshot()
        with self.assertRaisesRegex(m.Invalid, 'Local skill changes'):
            m.install(self.project, five)
        self.assertEqual(before_rollback, self.snapshot())

    def test_version_three_recovery_refuses_damaged_backup_then_restores(self):
        five, six = self.sources()
        m.install(self.project, five)
        baseline = self.snapshot()
        lock = self.project / m.LOCK
        replace = m.os.replace

        def fail_lock(src, dst):
            if Path(dst) == lock:
                raise OSError('injected lock failure')
            return replace(src, dst)

        with patch.object(m.os, 'replace', side_effect=fail_lock):
            with patch.object(m, '_recover', side_effect=OSError('interrupted recovery')):
                with self.assertRaisesRegex(OSError, 'interrupted recovery'):
                    m.install(self.project, six)
        journal = self.project / m.JOURNAL
        info = json.loads(journal.read_text())
        self.assertEqual(3, info['schema_version'])
        self.assertEqual(7, len(info['entries']))
        self.assertEqual({'kind': 'absent'}, info['entries'][5])
        self.assertTrue((self.project / '.agents/skills/discover-topics/SKILL.md').is_file())
        saved_lock = self.project / info['backup'] / '6'
        good_bytes = saved_lock.read_bytes()
        saved_lock.write_text('damaged')
        before_bad_recovery = self.snapshot()
        with self.assertRaisesRegex(m.Invalid, 'checksum mismatch'):
            m.recover(self.project)
        self.assertEqual(before_bad_recovery, self.snapshot())
        saved_lock.write_bytes(good_bytes)
        self.assertEqual('restored', m.recover(self.project))
        self.assertEqual(baseline, self.snapshot())
        m.check(self.project)
