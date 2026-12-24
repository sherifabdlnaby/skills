"""Tests for the version:check mise file task, run against throwaway git repos."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

TASK = Path(__file__).resolve().parents[1] / "mise" / "tasks" / "version" / "check"

PLUGINS = {
    "": ("./", ["./skills/top"], "./hooks/hooks.json"),
    "skills/": ("./skills", ["./nested"], "nested/hooks/hooks.json"),
    "elsewhere/": ("./elsewhere", ["./only.md"], "hooks/hooks.json"),
}
MANIFESTS = [
    f"{root}{harness}/plugin.json"
    for root in PLUGINS
    for harness in (".claude-plugin", ".cursor-plugin", ".antigravity-plugin")
]

# A git hook exports GIT_DIR, which would point every git call below at the real repo.
ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class VersionCheckTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.git("init", "-q", "-b", "main")
        self.write(
            ".claude-plugin/marketplace.json",
            json.dumps({"plugins": [{"source": p[0]} for p in PLUGINS.values()]}),
        )
        for path in MANIFESTS:
            _, skills, hooks = PLUGINS[path.split(".")[0]]
            self.write(path, manifest("1.2.3", skills, hooks))
        self.write("hooks/hooks.json", "{}\n")
        self.write("skills/top/SKILL.md", "top\n")
        self.write("skills/nested/SKILL.md", "nested\n")
        self.write("README.md", "not shipped\n")
        self.commit("base")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args):
        subprocess.run(
            ["git", *args], cwd=self.repo, env=ENV, check=True, capture_output=True
        )

    def write(self, path, text):
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git(
            "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", message
        )

    def run_task(self, fix=False, bump=None):
        env = {
            k: v
            for k, v in ENV.items()
            if not k.startswith("usage_") and k != "BASE_REF"
        }
        if fix:
            env["usage_fix"] = "true"
        if bump:
            env["usage_bump"] = bump
        return subprocess.run(
            ["bash", str(TASK)], cwd=self.repo, env=env, capture_output=True, text=True
        )

    def versions(self):
        return {json.loads((self.repo / p).read_text())["version"] for p in MANIFESTS}

    def set_version(self, path, version):
        content = json.loads((self.repo / path).read_text())
        self.write(path, json.dumps({**content, "version": version}, indent=2) + "\n")

    def set_all(self, version):
        for path in MANIFESTS:
            self.set_version(path, version)

    def test_unchanged_content_passes(self):
        self.write("README.md", "edited, still not shipped\n")
        self.commit("docs")
        self.assertEqual(self.run_task().returncode, 0)

    def test_changed_content_without_a_higher_version_fails(self):
        self.write("skills/top/SKILL.md", "changed\n")
        for version in ("1.2.3", "1.2.2"):
            with self.subTest(version):
                self.set_all(version)
                self.commit(f"change at {version}")
                result = self.run_task()
                self.assertEqual(result.returncode, 1)
                self.assertIn("mise run version:check --fix", result.stderr)

    def test_change_to_any_plugin_bumps_every_plugin(self):
        for path in (
            "hooks/hooks.json",
            "hooks.json",
            "agents/helper.md",
            "skills/top/SKILL.md",
            "skills/nested/SKILL.md",
            "elsewhere/only.md",
        ):
            with self.subTest(path):
                self.git("reset", "-q", "--hard", "origin/main")
                self.write(path, "changed\n")
                self.commit("change")
                self.assertEqual(self.run_task().returncode, 1)
                self.assertEqual(self.run_task(fix=True).returncode, 0)
                self.assertEqual(self.versions(), {"1.2.4"})
                self.commit("bump")
                self.assertEqual(self.run_task().returncode, 0)

    def test_one_manifest_with_another_version_fails_until_fixed(self):
        for path in (
            ".antigravity-plugin/plugin.json",
            "skills/.claude-plugin/plugin.json",
        ):
            with self.subTest(path):
                self.git("reset", "-q", "--hard", "origin/main")
                self.set_version(path, "1.2.9")
                self.commit("bump one manifest")
                result = self.run_task()
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"{path}: 1.2.9", result.stderr)
                self.assertEqual(self.run_task(fix=True).returncode, 0)
                self.assertEqual(self.versions(), {"1.2.9"})
                self.commit("align")
                self.assertEqual(self.run_task().returncode, 0)

    def test_second_fix_is_a_no_op(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.run_task(fix=True)
        before = {p: (self.repo / p).read_text() for p in MANIFESTS}
        self.run_task(fix=True)
        after = {p: (self.repo / p).read_text() for p in before}
        self.assertEqual(after, before)

    def test_fix_keeps_manifest_formatting(self):
        self.write("skills/top/SKILL.md", "changed\n")
        original = (self.repo / MANIFESTS[0]).read_text()
        self.run_task(fix=True)
        self.assertEqual(
            (self.repo / MANIFESTS[0]).read_text(),
            original.replace("1.2.3", "1.2.4"),
        )

    def test_bump_minor_raises_an_earlier_patch_bump(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.run_task(fix=True)
        self.run_task(fix=True, bump="minor")
        self.assertEqual(self.versions(), {"1.3.0"})

    def test_fix_compares_versions_as_numbers(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.set_all("1.2.10")
        self.run_task(fix=True)
        self.assertEqual(self.versions(), {"1.2.10"})

    def test_fix_counts_uncommitted_and_untracked_files(self):
        for path in ("skills/top/SKILL.md", "skills/nested/new.md"):
            with self.subTest(path):
                self.git("reset", "-q", "--hard", "origin/main")
                self.write(path, "not committed\n")
                self.run_task(fix=True)
                self.assertEqual(self.versions(), {"1.2.4"})


def manifest(version, skills, hooks):
    return (
        json.dumps({"version": version, "skills": skills, "hooks": hooks}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    unittest.main()
