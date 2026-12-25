"""Tests for the version:bump mise file task, run against throwaway git repos."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

TASK = Path(__file__).resolve().parents[1] / "mise" / "tasks" / "version" / "bump"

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


class VersionBumpTest(unittest.TestCase):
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
        self.git("update-ref", "refs/tags/v1.2.3", "HEAD")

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

    def run_task(self, base=None, part=None):
        env = {k: v for k, v in ENV.items() if not k.startswith("usage_")}
        if base:
            env["usage_base"] = base
        if part:
            env["usage_part"] = part
        return subprocess.run(
            ["bash", str(TASK)], cwd=self.repo, env=env, capture_output=True, text=True
        )

    def bump(self, **options):
        result = self.run_task(**options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def versions(self):
        return {json.loads((self.repo / p).read_text())["version"] for p in MANIFESTS}

    def set_version(self, path, version):
        content = json.loads((self.repo / path).read_text())
        self.write(path, json.dumps({**content, "version": version}, indent=2) + "\n")

    def set_all(self, version):
        for path in MANIFESTS:
            self.set_version(path, version)

    def test_unchanged_content_keeps_the_version(self):
        self.write("README.md", "edited, still not shipped\n")
        self.commit("docs")
        self.assertEqual(self.bump(), "")
        self.assertEqual(self.versions(), {"1.2.3"})

    def test_change_to_any_plugin_bumps_every_plugin(self):
        for path in (
            "hooks/hooks.json",
            "hooks.json",
            "skills/top/SKILL.md",
            "skills/nested/SKILL.md",
            "elsewhere/only.md",
        ):
            with self.subTest(path):
                self.git("reset", "-q", "--hard", "v1.2.3")
                self.write(path, "changed\n")
                self.commit("change")
                self.assertEqual(self.bump(), "1.2.4")
                self.assertEqual(self.versions(), {"1.2.4"})

    def test_change_to_a_manifest_is_a_shipped_change(self):
        path = "skills/.cursor-plugin/plugin.json"
        self.write(path, manifest("1.2.3", ["./nested"], "nested/hooks/other.json"))
        self.commit("other hooks")
        self.assertEqual(self.bump(), "1.2.4")

    def test_part_decides_the_version(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.commit("change")
        for part, expected in (
            ("patch", "1.2.4"),
            ("minor", "1.3.0"),
            ("major", "2.0.0"),
        ):
            with self.subTest(part):
                self.assertEqual(self.bump(part=part), expected)
                self.assertEqual(self.versions(), {expected})

    def test_version_edited_by_hand_is_overwritten(self):
        self.set_version(MANIFESTS[0], "9.9.9")
        self.commit("bump one manifest by hand")
        self.assertEqual(self.bump(), "1.2.4")
        self.assertEqual(self.versions(), {"1.2.4"})

    def test_default_base_is_the_last_release_on_the_branch(self):
        self.git("checkout", "-q", "-b", "other")
        self.write("skills/top/SKILL.md", "other branch\n")
        self.commit("other")
        self.git("update-ref", "refs/tags/v7.0.0", "HEAD")
        self.git("checkout", "-q", "main")
        self.write("skills/top/SKILL.md", "changed\n")
        self.commit("change")
        self.assertEqual(self.bump(), "1.2.4")

    def test_explicit_base_wins_over_the_last_release(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.commit("change")
        self.write("README.md", "docs\n")
        self.commit("docs")
        self.assertEqual(self.bump(base="HEAD^1"), "")

    def test_bump_keeps_manifest_formatting(self):
        self.write("skills/top/SKILL.md", "changed\n")
        self.commit("change")
        original = (self.repo / MANIFESTS[0]).read_text()
        self.bump()
        self.assertEqual(
            (self.repo / MANIFESTS[0]).read_text(),
            original.replace("1.2.3", "1.2.4"),
        )

    def test_unreadable_manifest_fails_instead_of_skipping_the_release(self):
        self.write("skills/.claude-plugin/plugin.json", "{")
        self.commit("broken manifest")
        self.assertNotEqual(self.run_task().returncode, 0)

    def test_base_version_that_is_no_release_version_fails(self):
        self.set_all("1.2.3-rc.1")
        self.commit("release candidate")
        self.write("skills/top/SKILL.md", "changed\n")
        self.commit("change")
        result = self.run_task(base="HEAD^1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("1.2.3-rc.1", result.stderr)
        self.assertEqual(self.versions(), {"1.2.3-rc.1"})


def manifest(version, skills, hooks):
    return (
        json.dumps({"version": version, "skills": skills, "hooks": hooks}, indent=2)
        + "\n"
    )


if __name__ == "__main__":
    unittest.main()
