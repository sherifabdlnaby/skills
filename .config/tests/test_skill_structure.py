import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skill_structure.py"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def skill(root: Path, rel: str, up: str) -> None:
    name = rel.rsplit("/", 1)[-1]
    write(
        root / rel / "SKILL.md",
        f"---\nname: {name}\n---\nSee [guide](references/guide.md).\n",
    )
    write(root / rel / "references/guide.md", "# Guide\n")
    write(
        root / rel / "README.md", f"[All skills]({up})\n\nSee [`SKILL.md`](SKILL.md).\n"
    )


def marketplace(plugins: dict[str, str]) -> str:
    return json.dumps(
        {"plugins": [{"name": n, "source": s} for n, s in plugins.items()]}
    )


class SkillStructureTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        write(self.root / "skills/README.md", "# Skills\n")
        skill(self.root, "skills/alpha", "../")
        skill(self.root, "skills/variants/beta", "../../README.md")
        write(
            self.root / "README.md",
            "[alpha](skills/alpha/) | [beta](skills/variants/beta/)\n",
        )
        self.plugins: dict[str, str] = {}
        self.add_plugin(
            "skills", "./", ["./skills/", "./skills/variants", "./skills/vendor"]
        )

    def add_plugin(self, name: str, source: str, skills: object) -> None:
        self.plugins[name] = source
        for path in (".claude-plugin", ".cursor-plugin", ".agents/plugins"):
            write(self.root / path / "marketplace.json", marketplace(self.plugins))
        for path in (".claude-plugin", ".cursor-plugin", ".antigravity-plugin"):
            write(
                self.root / source / path / "plugin.json",
                json.dumps({"skills": skills}),
            )

    def run_check(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, SCRIPT, "--root", self.root],
            capture_output=True,
            text=True,
        )

    def assert_fails(self, path: str, fix: str) -> None:
        result = self.run_check()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"{path}: ", result.stdout)
        self.assertIn(f"Fix: {fix}", result.stdout)

    def test_well_formed_tree_passes(self) -> None:
        result = self.run_check()
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_skills_folder_listed_in_a_manifest_is_checked(self) -> None:
        write(self.root / "packs/extra/README.md", "# Extra\n")
        write(self.root / "packs/extra/delta/SKILL.md", "---\nname: delta\n---\n")
        write(self.root / "packs/extra/delta/README.md", "[`SKILL.md`](SKILL.md)\n")
        self.assertEqual(self.run_check().returncode, 0)

        self.add_plugin(
            "skills",
            "./",
            ["./skills/", "./skills/variants", "./skills/vendor", "./packs/extra"],
        )
        self.assert_fails(
            "packs/extra/delta/README.md", "add a link to [All skills](../)"
        )
        self.assert_fails("README.md", "add [delta](packs/extra/delta/README.md)")

    def test_manifest_path_to_a_single_skill_is_checked(self) -> None:
        write(self.root / "solo/gamma/SKILL.md", "---\nname: gamma\n---\n")
        self.add_plugin("solo", "./solo", "./gamma")
        self.assert_fails("solo/gamma/README.md", "add a README.md")

    def test_skill_shipped_by_two_plugins_is_reported_once(self) -> None:
        self.add_plugin("alpha", "./skills", ["./alpha"])
        (self.root / "skills/alpha/README.md").unlink()
        result = self.run_check()
        self.assertEqual(result.stdout.count("skills/alpha/README.md: missing"), 1)

    def test_vendored_skill_is_ignored_for_internal_rules(self) -> None:
        write(self.root / "skills/vendor/gamma/SKILL.md", "---\nname: other\n---\n")
        write(self.root / "skills/vendor/gamma/references/orphan.md", "# Orphan\n")
        write(
            self.root / "README.md",
            "[alpha](skills/alpha/) | [beta](skills/variants/beta/) | [gamma](skills/vendor/gamma/SKILL.md)\n",
        )
        self.assertEqual(self.run_check().returncode, 0)

    def test_vendored_skill_missing_from_root_readme_fails(self) -> None:
        write(self.root / "skills/vendor/gamma/SKILL.md", "---\nname: gamma\n---\n")
        self.assert_fails(
            "README.md", "add [gamma](skills/vendor/gamma/SKILL.md) to a Vendored row"
        )

    def test_removed_skill_in_root_readme_fails(self) -> None:
        write(
            self.root / "README.md",
            "[alpha](skills/alpha/README.md) | [beta](skills/variants/beta/README.md) | [gone](skills/gone/README.md)\n",
        )
        self.assert_fails("README.md", "remove the link to skills/gone/ from README.md")

    def test_removed_vendored_skill_in_root_readme_fails(self) -> None:
        write(
            self.root / "README.md",
            "[alpha](skills/alpha/README.md) | [beta](skills/variants/beta/README.md) | [gone](skills/vendor/gone/SKILL.md)\n",
        )
        self.assert_fails(
            "README.md", "remove the link to skills/vendor/gone/ from README.md"
        )

    def test_skill_without_readme_fails(self) -> None:
        (self.root / "skills/alpha/README.md").unlink()
        self.assert_fails("skills/alpha/README.md", "add a README.md")

    def test_readme_without_skill_md_link_fails(self) -> None:
        write(self.root / "skills/alpha/README.md", "[All skills](../)\n")
        self.assert_fails(
            "skills/alpha/README.md", "add a link to [`SKILL.md`](SKILL.md)"
        )

    def test_readme_without_up_link_fails(self) -> None:
        write(self.root / "skills/variants/beta/README.md", "[`SKILL.md`](SKILL.md)\n")
        self.assert_fails(
            "skills/variants/beta/README.md", "add a link to [All skills](../../)"
        )

    def test_skill_missing_from_root_readme_fails(self) -> None:
        write(self.root / "README.md", "[alpha](skills/alpha/)\n")
        self.assert_fails("README.md", "add [beta](skills/variants/beta/README.md)")

    def test_root_readme_links_to_skill_readme_pass(self) -> None:
        write(
            self.root / "README.md",
            "[alpha](skills/alpha/README.md) | [beta](skills/variants/beta/README.md)\n",
        )
        result = self.run_check()
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_name_unlike_folder_fails(self) -> None:
        write(
            self.root / "skills/alpha/SKILL.md",
            "---\nname: alfa\n---\n[g](references/guide.md)\n",
        )
        self.assert_fails("skills/alpha/SKILL.md", "set `name: alpha`")

    def test_orphan_reference_fails(self) -> None:
        write(self.root / "skills/alpha/references/lost.md", "# Lost\n")
        self.assert_fails("skills/alpha/references/lost.md", "link it from SKILL.md")

    def test_reference_reached_through_another_page_passes(self) -> None:
        write(self.root / "skills/alpha/references/guide.md", "[deep](deep/more.md)\n")
        write(self.root / "skills/alpha/references/deep/more.md", "# More\n")
        self.assertEqual(self.run_check().returncode, 0)

    def test_pointer_to_a_renamed_section_of_another_skill_fails(self) -> None:
        write(
            self.root / "skills/alpha/references/guide.md",
            "The rules live in the **beta** skill, under Code\ncomments. Load it first.\n",
        )
        beta = self.root / "skills/variants/beta/SKILL.md"
        body = "---\nname: beta\n---\n[g](references/guide.md)\n\n## {}\n"
        write(beta, body.format("Code comments"))
        self.assertEqual(self.run_check().returncode, 0)

        write(beta, body.format("Comments"))
        self.assert_fails(
            "skills/alpha/references/guide.md",
            "name one heading of skills/variants/beta/SKILL.md, then a period: Comments",
        )

    def test_pointer_to_a_section_with_commas_in_its_name_passes(self) -> None:
        write(
            self.root / "skills/alpha/references/guide.md",
            "- See the **beta** skill, under Rebase, merge, conflicts\n- Next item\n",
        )
        write(
            self.root / "skills/variants/beta/SKILL.md",
            "---\nname: beta\n---\n[g](references/guide.md)\n\n## Rebase, merge, conflicts\n",
        )
        result = self.run_check()
        self.assertEqual((result.returncode, result.stdout), (0, ""))

    def test_pointer_to_a_section_of_an_unknown_skill_fails(self) -> None:
        write(
            self.root / "skills/alpha/references/guide.md",
            "The rules live in the **gamma** skill, under Tests.\n",
        )
        self.assert_fails(
            "skills/alpha/references/guide.md", "name a skill this repo ships"
        )

    def test_marketplaces_that_disagree_fail(self) -> None:
        write(
            self.root / ".agents/plugins/marketplace.json",
            marketplace({"skills": "./", "extra": "./"}),
        )
        self.assert_fails(".agents/plugins/marketplace.json", "list the same plugins")

    def test_cursor_skills_not_a_list_fails(self) -> None:
        write(
            self.root / ".cursor-plugin/plugin.json", json.dumps({"skills": "skills"})
        )
        self.assert_fails(".cursor-plugin/plugin.json", 'write `"skills": [')

    def test_missing_antigravity_manifest_fails(self) -> None:
        (self.root / ".antigravity-plugin/plugin.json").unlink()
        self.assert_fails(
            ".antigravity-plugin/plugin.json",
            "add .antigravity-plugin/plugin.json for Antigravity",
        )

    def test_antigravity_skills_not_a_list_fails(self) -> None:
        write(
            self.root / ".antigravity-plugin/plugin.json",
            json.dumps({"skills": "skills"}),
        )
        self.assert_fails(".antigravity-plugin/plugin.json", 'write `"skills": [')


if __name__ == "__main__":
    unittest.main()
