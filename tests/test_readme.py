import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text()


class ReadmeClaimsTest(unittest.TestCase):
    def test_now_line_carries_no_month_to_go_stale(self):
        self.assertIn("**Now:**", README)
        self.assertNotIn("**Now (", README)

    def test_headline_claims_stay_the_checked_ones(self):
        self.assertIn("12 merged upstream pull requests by 31 Dec 2026", README)
        self.assertNotIn("12+", README)
        self.assertIn("Sillage](https://t3hj.github.io/Sillage/) — JavaScript PWA", README)
        self.assertIn("2,097 scents · 587 guides (31 Dec 2026)", README)
        self.assertIn("134 verified bottle photos (31 Dec 2026)", README)
        self.assertNotIn("Dot Leader", README)
        self.assertNotIn("Menu Scanner", README)


if __name__ == "__main__":
    unittest.main()
