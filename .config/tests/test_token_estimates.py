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
        write(
            self.root / "skills/alpha/README.md",
            "\n".join(
                (
                    "# alpha",
                    "",
                    "![Auto][trigger-auto] ![999 tokens][tokens-skill]",
                    "",
                    "[trigger-auto]: https://img.shields.io/badge/auto-2ea44f",
                    "[tokens-skill]: https://img.shields.io/badge/tokens-999-57606a",
                    "",
                )
            ),
        )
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
                    "| Plugin | Includes | Folder |",
                    "| --- | --- | --- |",
                    "| `p` | Only [`alpha`](skills/alpha/README.md). | [`.claude-plugin/`](.claude-plugin/) |",
                    "",
                    "| Skill | What it is | Details |",
                    "| --- | --- | --- |",
                    "| [`alpha`](skills/alpha/README.md) | Use alpha. | ![Auto][a]<br>![999 tokens][tokens-alpha] |",
                    "| [Vendored](skills/vendor/README.md)<sup>*</sup> | [`beta`](skills/vendor/beta/SKILL.md) | ![888 tokens][tokens-vendor] |",
                    "",
                    "[tokens-alpha]: https://img.shields.io/badge/tokens-999-57606a",
                    "[tokens-vendor]: https://img.shields.io/badge/tokens-888-57606a",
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
        self.assertIn("skills/alpha/README.md", check.stderr)

        fix = self.run_tokens("--fix")
        self.assertEqual(fix.returncode, 0, fix.stdout + fix.stderr)

        updated = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn(
            "| `p` | Only [`alpha`](skills/alpha/README.md). | [`.claude-plugin/`](.claude-plugin/) |",
            updated,
        )
        self.assertIn("![Auto][a]<br>![9 tokens][tokens-alpha]", updated)
        self.assertIn("![13 tokens][tokens-vendor]", updated)
        self.assertIn(
            "[tokens-alpha]: https://img.shields.io/badge/tokens-9-57606a?style=flat-square&labelColor=24292f&logo=",
            updated,
        )
        self.assertIn(
            "[tokens-vendor]: https://img.shields.io/badge/tokens-13-57606a?style=flat-square&labelColor=24292f&logo=",
            updated,
        )

        skill_readme = (self.root / "skills/alpha/README.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("![Auto][trigger-auto] ![9 tokens][tokens-skill]", skill_readme)
        self.assertIn(
            "[tokens-skill]: https://img.shields.io/badge/tokens-9-57606a?style=flat-square&labelColor=24292f&logo=",
            skill_readme,
        )

        again = self.run_tokens()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)


if __name__ == "__main__":
    unittest.main()
