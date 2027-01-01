"""Helpers shared by the tests that hold the skills' prose to its rules."""

import re
import unittest


def flat(text):
    """Collapse whitespace so a rule wrapped across lines still matches."""
    return " ".join(text.split())


def section(text, heading):
    """Return one `## heading` section, up to the next one."""
    found = re.search(rf"(?ms)^## {heading}\n.*?(?=^## |\Z)", text)
    if not found:
        raise AssertionError(f"no '## {heading}' section")
    return found.group(0)


def rule(text, number):
    """Return one numbered rule from SKILL.md's Rules list."""
    found = re.search(rf"(?ms)^{number}\. .*?(?=^\d+\. |^## |\Z)", text)
    if not found:
        raise AssertionError(f"SKILL.md has no rule {number}")
    return found.group(0)


class ProseTestCase(unittest.TestCase):
    """A test over one skill's files; subclasses set `skill` to its directory."""

    skill = None

    def read(self, relative):
        return (self.skill / relative).read_text(encoding="utf-8")

    def expect(self, label, text, pattern, why):
        if not re.search(pattern, flat(text)):
            self.fail(f"{label}: {why} — nothing matched {pattern!r}")
