import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vendor_overrides import apply  # noqa: E402

BLOCK = """---
name: humanizer
description: |
  First line.
  Second line.
license: MIT
---
Body.
"""


class ApplyTest(unittest.TestCase):
    def test_new_key_and_block_description_both_apply(self) -> None:
        out = apply(BLOCK, {"disable-model-invocation": True, "description": "Short."})
        self.assertEqual(
            out,
            "---\nname: humanizer\ndisable-model-invocation: true\n"
            'description: "Short."\nlicense: MIT\n---\nBody.\n',
        )

    def test_null_removes_the_key(self) -> None:
        out = apply(BLOCK, {"description": None})
        self.assertEqual(out, "---\nname: humanizer\nlicense: MIT\n---\nBody.\n")


if __name__ == "__main__":
    unittest.main()
