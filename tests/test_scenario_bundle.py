# SPDX-License-Identifier: MPL-2.0
import json
from pathlib import Path
import shutil
import unittest
from unittest.mock import patch

import test_installer

m = test_installer.m


class ScenarioBundleTests(unittest.TestCase):
    setUp = test_installer.InstallerTests.setUp
    make_source = test_installer.InstallerTests.make_source
    write_profile = test_installer.InstallerTests.write_profile
    snapshot = test_installer.InstallerTests.snapshot
    names = ('article-update', 'article-from-sources', 'article-from-topic')

    def expanded_source(self):
        source = self.make_source('expanded', '0.2.0')
        manifest_path = source / 'package-manifest.json'
        manifest = json.loads(manifest_path.read_text())
        for name in self.names:
            rel = f'skills/{name}/SKILL.md'
            path = source / rel
            path.parent.mkdir()
            path.write_text(name)
            manifest['files'][rel] = m.sha(path)
        manifest_path.write_text(json.dumps(manifest))
        return source

    def test_two_skill_upgrade_repeat_and_rollback(self):
        m.install(self.project, self.source)
        baseline = self.snapshot()
        expanded = self.expanded_source()
        m.install(self.project, expanded)
        lock = self.project / m.LOCK
        self.assertTrue(all((self.project / '.agents/skills' / n / 'SKILL.md').is_file() for n in self.names))
        self.assertEqual(7, len(json.loads(lock.read_text())['files']))
        stamp = lock.stat().st_mtime_ns
        self.assertEqual('unchanged', m.install(self.project, expanded))
        self.assertEqual(stamp, lock.stat().st_mtime_ns)
        m.install(self.project, self.source)
        self.assertEqual(baseline, self.snapshot())

    def test_existing_scenario_requires_exact_adoption(self):
        local = self.project / '.agents/skills/article-update/SKILL.md'
        local.parent.mkdir(parents=True)
        local.write_text('local version')
        m.install(self.project, self.source)
        before = self.snapshot()
        expanded = self.expanded_source()
        with self.assertRaises(m.Invalid):
            m.install(self.project, expanded)
        self.assertEqual(before, self.snapshot())
        manifest = self.base / 'adopt.json'
        manifest.write_text(json.dumps({'files': {local.relative_to(self.project).as_posix(): m.sha(local)}}))
        m.install(self.project, expanded, manifest)
        m.check(self.project)
        self.assertEqual('article-update', local.read_text())

    def test_failed_scenario_copy_restores_legacy_state(self):
        m.install(self.project, self.source)
        before = self.snapshot()
        expanded = self.expanded_source()
        copytree = shutil.copytree
        failed = False
        def fail_once(src, dst, *args, **kwargs):
            nonlocal failed
            if Path(dst) == self.project / '.agents/skills/article-from-topic' and not failed:
                failed = True
                raise OSError('simulated copy failure')
            return copytree(src, dst, *args, **kwargs)
        with patch.object(m.shutil, 'copytree', side_effect=fail_once):
            with self.assertRaisesRegex(OSError, 'simulated'):
                m.install(self.project, expanded)
        self.assertEqual(before, self.snapshot())
        m.check(self.project)
