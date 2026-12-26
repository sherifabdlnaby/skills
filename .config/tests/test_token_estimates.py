import json
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / ".config/token_estimates.py"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class TokenEstimatesTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

        write(
            self.root / ".claude-plugin/marketplace.json",
            json.dumps({"plugins": [{"name": "p", "source": "./"}]}),
        )
        write(
            self.root / ".claude-plugin/plugin.json",
            json.dumps({"skills": ["./skills/", "./skills/vendor"]}),
        )
        write(
            self.root / "skills/alpha/SKILL.md", "---\nname: alpha\n---\nHello world.\n"
        )
        write(self.root / "skills/alpha/README.md", "# alpha\n")
        write(
            self.root / "skills/vendor/beta/SKILL.md",
            "---\nname: beta\n---\nOne two three four five six.\n",
        )
        write(
            self.root / "skills-lock.json",
            json.dumps(
                {
                    "skills": {
                        "beta": {
                            "source": "owner/repo",
                            "skillPath": "skills/beta/SKILL.md",
                        }
                    }
                }
            ),
        )
        write(
            self.root / "README.md",
            "\n".join(
                (
                    "# Intro",
                    "",
                    "| Other | Value |",
                    "| --- | --- |",
                    "| keep | unchanged |",
                    "",
                    "| Skill | When to use it | `SKILL.md` |",
                    "| --- | --- | ---: |",
                    "| [`alpha`](skills/alpha/README.md) | Use alpha. | `999` |",
                    "",
                    "| Skill | `SKILL.md` |",
                    "| --- | ---: |",
                    "| [`beta`](skills/vendor/beta/SKILL.md)<sup>*</sup> | `888` |",
                    "",
                )
            ),
        )

    def run_tokens(self, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "uv",
                "run",
                "--project",
                str(REPO),
                "--locked",
                "python",
                str(SCRIPT),
                "--root",
                str(self.root),
                *extra,
            ],
            capture_output=True,
            text=True,
        )

    def test_root_readme_token_column_is_checked_and_updated(self) -> None:
        check = self.run_tokens()
        self.assertEqual(check.returncode, 1, check.stdout + check.stderr)
        self.assertIn("README.md", check.stderr)

        fix = self.run_tokens("--fix")
        self.assertEqual(fix.returncode, 0, fix.stdout + fix.stderr)

        updated = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("| keep | unchanged |", updated)
        self.assertIn(
            "| [`alpha`](skills/alpha/README.md) | Use alpha.     |        `9` |",
            updated,
        )
        self.assertIn(
            "| [`beta`](skills/vendor/beta/SKILL.md)<sup>*</sup> |       `13` |",
            updated,
        )

        again = self.run_tokens()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)


if __name__ == "__main__":
    unittest.main()
