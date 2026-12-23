import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_matrix

ROOT = Path(__file__).resolve().parent.parent


def playbook_roles(text):
    """The roles a playbook applies: its roles: entries and its import_role names."""
    found = set(re.findall(r"import_role:\n\s+name: (\w+)", text))
    for _indent, block in re.findall(r"^( *)roles:\n((?:\1 .*\n|\s*#.*\n)*)", text, re.MULTILINE):
        found.update(re.findall(r"^\s*- (?:role: )?(\w+)\s*$", block, re.MULTILINE))
    return found


class Complete(unittest.TestCase):
    """Every playbook is in the matrix or listed as left out, so a new one cannot go unnoticed."""

    def test_every_playbook_is_covered_or_listed(self):
        playbooks = {p.stem for p in ROOT.glob("*.yml")} - {"requirements"}
        covered = {e["playbook"] for e in check_matrix.MATRIX}
        self.assertEqual(playbooks, covered | set(check_matrix.NOT_COVERED))
        self.assertFalse(covered & set(check_matrix.NOT_COVERED))

    def test_every_uncovered_role_is_applied(self):
        applied = set()
        for playbook in {e["playbook"] for e in check_matrix.MATRIX}:
            applied |= playbook_roles((ROOT / f"{playbook}.yml").read_text())
        for role in check_matrix.NOT_COVERED_ROLES:
            self.assertIn(role, applied)


if __name__ == "__main__":
    unittest.main()
