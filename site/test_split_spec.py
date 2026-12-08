"""Tests for split_spec.py. Run from site/: python3 -m unittest test_split_spec"""

import unittest

from split_spec import BASE_URL, collect_anchors, rewrite_links, split_sections

FENCE4 = "````"
FENCE3 = "```"


def titles(text):
    return [title for title, _ in split_sections(text.split("\n"))]


class SplitSectionsTest(unittest.TestCase):
    def test_longer_fence_can_show_a_shorter_one(self):
        text = "\n".join(
            [
                "## Real",
                FENCE4 + "markdown",
                "An example of an unclosed fence:",
                FENCE3 + "bash",
                "## Example heading inside the outer fence",
                FENCE4,
                "## Next",
            ]
        )
        self.assertEqual(titles(text), [None, "Real", "Next"])

    def test_tilde_fence_is_not_closed_by_backticks(self):
        text = "\n".join(["## Real", "~~~", FENCE3, "## Inside", "~~~", "## Next"])
        self.assertEqual(titles(text), [None, "Real", "Next"])

    def test_fence_closes_only_on_bare_line(self):
        # A line that starts with the fence but has text after it is content.
        text = "\n".join(["## Real", FENCE3, FENCE3 + "js", "## Inside", FENCE3, "## Next"])
        self.assertEqual(titles(text), [None, "Real", "Next"])


class CollectAnchorsTest(unittest.TestCase):
    def test_headings_in_nested_fence_are_not_anchors(self):
        page = [
            "### Real",
            FENCE4 + "markdown",
            FENCE3,
            "### Example",
            FENCE4,
        ]
        anchors = {}
        collect_anchors(page, "page", anchors)
        self.assertEqual(anchors, {"real": "page"})


class RewriteLinksTest(unittest.TestCase):
    anchors = {"target": "other", "local": "page"}

    def rewrite(self, text):
        return rewrite_links(text, "page", self.anchors, set())

    def test_rewrites_cross_page_link(self):
        self.assertEqual(
            self.rewrite("See [it](#target)."),
            f"See [it]({BASE_URL}other/#target).",
        )

    def test_rewrites_link_with_code_label(self):
        self.assertEqual(
            self.rewrite("[`target`](#target)"),
            f"[`target`]({BASE_URL}other/#target)",
        )

    def test_leaves_links_in_fenced_code(self):
        text = "\n".join([FENCE3 + "markdown", "[it](#target)", FENCE3])
        self.assertEqual(self.rewrite(text), text)

    def test_leaves_links_in_indented_fence(self):
        text = "\n".join(["1. Step:", "", "   " + FENCE3 + "markdown", "   [it](#target)", "   " + FENCE3])
        self.assertEqual(self.rewrite(text), text)

    def test_leaves_links_in_inline_code(self):
        text = "Write `[it](#target)` to link."
        self.assertEqual(self.rewrite(text), text)


if __name__ == "__main__":
    unittest.main()
