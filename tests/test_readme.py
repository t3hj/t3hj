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
        # 599 is the page count, not the guide count: 560 guides
        # on 599 pages, and 192 brands — promoting pages into
        # guides overstated the catalogue beside the portfolio,
        # which already says it the checked way.
        self.assertIn("2,097 scents across 192 brands · 560 guides on 599 pages (1 Jan 2027)", README)
        self.assertNotIn("599 guides", README)
        self.assertNotIn("558 guides", README)
        import json
        status = json.loads((ROOT / "status.json").read_text())
        self.assertEqual(status["sillage"], {"scents": 2097, "guides": 560, "pages": 599, "brands": 192, "photos": 134})
        self.assertIn("134 verified bottle photos (1 Jan 2027)", README)
        self.assertNotIn("Dot Leader", README)
        self.assertNotIn("Menu Scanner", README)


    def test_hero_banner_carries_no_undated_figure(self):
        hero = (ROOT / "assets" / "hero.svg").read_text()
        # The banner chip read "Sillage · 2,097" — no unit, no
        # date, in the one image that never gets re-rendered when
        # the dated figures below it move.
        self.assertNotIn("2,097", hero)
        self.assertIn("Sillage · Live", hero)


    def test_board_images_say_what_is_in_them(self):
        # "Proof board" as alt text told a screen reader nothing
        # the image was there to prove.
        self.assertIn("![Proof board listing Sillage, FPL Scout", README)
        self.assertIn("![Shopfront self-check scores for", README)


    def test_shopfront_heading_score_carries_its_date(self):
        # The demo heading read "41/100 to 99/100" with no date:
        # the 99 is a snapshot that goes stale in silence, unlike
        # every other figure on the page.
        self.assertIn("41/100 to 99/100 (checked 31 Dec 2026)", README)

    def test_shopfront_board_carries_its_updated_stamp(self):
        # The proof board stamps its updated date in the image;
        # the shopfront board did not, so its scores cropped or
        # screenshotted alone were undated figures, and the
        # README had to call them undated snapshots.
        import json

        updated = json.loads((ROOT / "status.json").read_text())["updated"]
        shopfront = (ROOT / "assets" / "shopfront.svg").read_text()
        self.assertIn(f"updated {updated}", shopfront)
        self.assertNotIn("undated snapshots", README)


if __name__ == "__main__":
    unittest.main()
