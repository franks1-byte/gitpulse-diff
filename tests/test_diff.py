"""Unit tests for Myers diff, unified diff, 3-way merge, and HTML diff."""
import unittest

from gitpulse.diff import merge3, myers_diff, render_html_diff, unified_diff


class GitPulseDiffTest(unittest.TestCase):
    def test_myers_diff_and_unified(self) -> None:
        a = "alpha\nbeta\ngamma\ndelta\n"
        b = "alpha\nbeta2\ngamma\nepsilon\ndelta\n"
        edits = myers_diff(a.splitlines(), b.splitlines())
        ops = [e.op for e in edits]
        self.assertIn("delete", ops)
        self.assertIn("insert", ops)
        u = unified_diff(a, b, "a.txt", "b.txt")
        self.assertIn("-beta", u)
        self.assertIn("+beta2", u)
        self.assertIn("+epsilon", u)

    def test_three_way_merge_clean(self) -> None:
        base = "line1\nline2\nline3\n"
        ours = "line1-ours\nline2\nline3\n"
        theirs = "line1\nline2\nline3-theirs\n"
        merged, conflicts = merge3(base, ours, theirs)
        self.assertEqual(conflicts, 0)
        self.assertEqual(merged, "line1-ours\nline2\nline3-theirs\n")

    def test_three_way_merge_conflict(self) -> None:
        base = "a\nb\nc\n"
        ours = "a\nb-ours\nc\n"
        theirs = "a\nb-theirs\nc\n"
        merged, conflicts = merge3(base, ours, theirs)
        self.assertEqual(conflicts, 1)
        self.assertIn("<<<<<<< OURS", merged)
        self.assertIn("b-ours", merged)
        self.assertIn("b-theirs", merged)
        self.assertIn(">>>>>>> THEIRS", merged)

    def test_html_diff_escapes_html(self) -> None:
        out = render_html_diff("<script>", "<b>")
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("&lt;b&gt;", out)


if __name__ == "__main__":
    unittest.main()
