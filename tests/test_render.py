"""The proof boards are only as honest as status.json.

A NaN score used to clamp to a full 100/100 bar and the weekly
Action would have committed it; a string score crashed after the
proof board had already been rewritten. These tests run the
renderer against a throwaway copy so a refused update is shown
to leave both published boards untouched.
"""

import datetime
import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class RenderTest(unittest.TestCase):
    def render(self, mutate):
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(ROOT / "scripts", tmp / "scripts")
        shutil.copytree(ROOT / "assets", tmp / "assets")
        status = json.loads((ROOT / "status.json").read_text())
        mutate(status)
        (tmp / "status.json").write_text(json.dumps(status))
        before = {name: (tmp / "assets" / name).read_text()
                  for name in ("proof-board.svg", "shopfront.svg")}
        result = subprocess.run(
            ["python3", str(tmp / "scripts" / "render.py")],
            capture_output=True, text=True)
        after = {name: (tmp / "assets" / name).read_text() for name in before}
        return result, before, after

    def test_current_status_renders(self):
        result, _, after = self.render(lambda s: None)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("134 verified bottle photos", after["proof-board.svg"])

    def test_bad_scores_are_refused_and_boards_untouched(self):
        for score in ("99", True, 99.6, -1, 101, None):
            with self.subTest(score=score):
                result, before, after = self.render(
                    lambda s, score=score: s["shopfront"][0].update(score=score))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_nan_score_is_refused(self):
        # json round-trips NaN as the bare token NaN, which is how
        # a hand-edited status file would carry it.
        result, before, after = self.render(
            lambda s: s["shopfront"][0].update(score=float("nan")))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)

    def test_overlong_rows_are_refused_instead_of_running_off_the_board(self):
        for mutate in (
            lambda s: s["projects"][0].update(proof="x" * 90),
            lambda s: s["projects"][0].update(name="x" * 40),
            lambda s: s["shopfront"][0].update(repo="x" * 40),
            lambda s: s.update(updated="31 Dec 2026"),
            lambda s: s["projects"][0].pop("proof"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()


class RenderHonestyTest(RenderTest):
    def test_impossible_and_future_dates_are_refused(self):
        for updated in ("2026-02-31", "2999-01-01"):
            with self.subTest(updated=updated):
                result, before, after = self.render(
                    lambda s, updated=updated: s.update(updated=updated))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_sillage_figures_must_match_the_proof_line(self):
        result, before, after = self.render(
            lambda s: s["sillage"].update(scents=2098))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)

    def test_a_figure_inside_a_bigger_figure_is_not_a_match(self):
        # 97 is inside 2,097, 87 inside 587 and 34 inside 134:
        # each used to pass the proof-line check as a substring.
        for key, value in (("scents", 97), ("guides", 87), ("photos", 34)):
            with self.subTest(key=key):
                result, before, after = self.render(
                    lambda s, key=key, value=value: s["sillage"].update({key: value}))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_a_conflicting_sillage_figure_anywhere_is_refused(self):
        # The right figure being present too does not excuse the
        # wrong one printed beside it, or in another row.
        for mutate in (
            lambda s: s["projects"][0].update(
                proof="2,098 scents \u00b7 2,097 scents \u00b7 587 guides \u00b7 134 verified bottle photos"),
            lambda s: s["projects"][1].update(
                proof="2,098 scents \u00b7 last checked 18 Dec 2026"),
            lambda s: s["projects"][1].update(
                proof="588 guides \u00b7 last checked 18 Dec 2026"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_wide_control_and_renamed_duplicate_rows_are_refused(self):
        for mutate in (
            # 20 wide glyphs are 40 columns on a 28-column board.
            lambda s: s["projects"][0].update(name="香" * 20),
            lambda s: s["projects"][0].update(proof="fine\nnext line"),
            lambda s: s["projects"][0].update(name="Sillage\u202e"),
            lambda s: s["projects"].append(
                dict(s["projects"][0], name=" sillage ")),
            lambda s: s["shopfront"].append(
                dict(s["shopfront"][0], repo="AGENT-RECEIPTS")),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_repeated_rows_are_refused(self):
        for mutate in (
            lambda s: s["projects"].append(dict(s["projects"][0])),
            lambda s: s["shopfront"].append(dict(s["shopfront"][0])),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)
    def test_invisible_marks_are_refused(self):
        for mark in ("\u200b", "\u200e", "\u061c", "\ufeff"):
            result, before, after = self.render(
                lambda s, mark=mark: s["projects"][0].update(
                    proof="2,097 scents" + mark + " · 587 guides · 134 verified bottle photos"))
            self.assertNotEqual(result.returncode, 0, repr(mark))
            self.assertEqual(before, after)


class RenderWidthTest(RenderTest):
    def test_capital_ws_do_not_fit_by_character_count(self):
        # 28/72/30 characters passed the old column count and
        # rendered at roughly twice the column width.
        for mutate in (
            lambda s: s["projects"][0].update(name="W" * 28),
            lambda s: s["projects"][0].update(proof="W" * 72),
            lambda s: s["shopfront"][0].update(repo="W" * 30),
            lambda s: s["projects"][0].update(name="Sillage\u034f"),
            lambda s: s["projects"][0].update(name="Sillage\U000e0020"),
            lambda s: s.update(updated="1900-01-01"),
            lambda s: s["sillage"].update(brands="206"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderCrossCheckTest(RenderTest):
    def test_shopfront_row_and_proof_quote_must_agree(self):
        result, before, after = self.render(
            lambda s: s["shopfront"][0].update(score=50))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)
        # Spacing around the slash is the same quote.
        result, before, after = self.render(
            lambda s: s["projects"][3].update(proof="v0.1.0 · shopfront 50 / 100"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)
        # "Out of" is the same quote without the slash.
        result, before, after = self.render(
            lambda s: s["projects"][3].update(proof="v0.1.0 · shopfront 50 out of 100"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)

    def test_a_proof_date_after_the_update_is_refused(self):
        for proof in ("team load last checked 18 Dec 2027",
                      "team load last checked 31 Feb 2026",
                      # The same claim in other spellings.
                      "team load last checked 18 December 2027",
                      "team load last checked December 18, 2027",
                      "team load last checked 2027-12-18",
                      "team load last checked 2026-02-31",
                      "team load last checked 18 Dec 1900",
                      "team load last checked 18th December 2027",
                      "team load last checked december 18 2027",
                      "team load last checked Dec 18 2027",
                      "team load last checked 18 dec. 2027",
                      "team load last checked 18/12/2027",
                      "team load last checked 18.12.2027",
                      "team load last checked 2027/12/18"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderSourceShapeTest(RenderTest):
    def test_the_same_name_spelled_two_ways_is_one_row(self):
        def duplicate(s):
            s["projects"].append(dict(s["projects"][0], name="Caf\u00e9"))
            s["projects"].append(dict(s["projects"][0], name="Cafe\u0301"))
        result, before, after = self.render(duplicate)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)
        result, before, after = self.render(
            lambda s: s["projects"][0].update(status="x" * 100000))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)

    def test_a_plain_host_has_plain_labels(self):
        for url in ("https://exam_ple.com/",
                    "https://" + "a" * 70 + ".com/",
                    "https://xn--80ak6aa92e.com/",
                    "https://-example.com/",
                    "https://example-.com/"):
            with self.subTest(url=url):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][0].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_hyphen_and_month_year_dates_are_dates(self):
        for proof in ("last checked 18-Dec-2027",
                      "last checked Dec-18-2027",
                      "last checked Dec 2027",
                      "last checked December 2027",
                      "last checked 2027-12"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        # The updated month itself is not the future.
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(proof="last checked Dec 2026"))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_junk_status_and_url_are_refused(self):
        for mutate in (
            lambda s: s["projects"][0].update(url="javascript:alert(1)"),
            lambda s: s["projects"][0].update(url="https://user:pass@example.com/"),
            lambda s: s["projects"][0].update(url="https://exam\u200bple.com/"),
            # The same mark percent-encoded, a NUL in the path, a
            # malformed escape, and a token in query or fragment.
            lambda s: s["projects"][0].update(url="https://exam%E2%80%8Bple.com/"),
            lambda s: s["projects"][0].update(url="https://example.com/%00"),
            lambda s: s["projects"][0].update(url="https://example.com/%zz"),
            lambda s: s["projects"][0].update(url="https://example.com/?token=abc"),
            lambda s: s["projects"][0].update(url="https://example.com/#access_token=abc"),
            lambda s: s["projects"][0].update(url="https://example.com:99999/"),
            lambda s: s["projects"][0].update(url="https://\u0435xample.com/"),
            lambda s: s["projects"][0].update(url="https://127.0.0.1/"),
            lambda s: s["projects"][0].update(url="https://example.com./"),
            lambda s: s["projects"][1].update(proof="\u2665" * 60),
            lambda s: s["projects"][0].update(status=42),
            lambda s: s["projects"][0].pop("url"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_a_conflicting_figure_in_any_spelling_or_field_is_refused(self):
        # Singular labels, "bottle photos" without "verified", and
        # figures sitting in the name or status field are the same
        # claim as the proof line's, however they are spelled.
        for mutate in (
            lambda s: s["projects"][1].update(
                proof="2,098 scent · 588 guide · 135 bottle photos"),
            lambda s: s["projects"][0].update(status="2,098 scents"),
            lambda s: s["projects"][1].update(name="FPL 2,098 scents"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_a_two_digit_year_is_still_a_date(self):
        for mutate in (
            lambda s: s["projects"][1].update(proof="checked 18 Dec '27"),
            lambda s: s["projects"][1].update(proof="checked Dec '27"),
            lambda s: s["projects"][1].update(proof="checked 18/12/27"),
            lambda s: s["projects"][1].update(proof="checked 12/2027"),
            lambda s: s["projects"][1].update(proof="checked 18 December, 2027"),
            lambda s: s["projects"][1].update(status="checked Dec 2027"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

    def test_a_score_quoted_in_the_status_must_agree_too(self):
        result, before, after = self.render(
            lambda s: s["projects"][3].update(status="marketplace · 50/100"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)


class RenderFigureSpellingTest(RenderTest):
    def test_hyphenated_and_label_first_figures_must_agree(self):
        for proof in ("2,098-scents \u00b7 2,097 scents \u00b7 587 guides \u00b7 134 verified bottle photos",
                      "scents: 2,098 \u00b7 2,097 scents \u00b7 587 guides \u00b7 134 verified bottle photos",
                      "guides 588 \u00b7 2,097 scents \u00b7 587 guides \u00b7 134 verified bottle photos"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][0].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderDateSpellingTest(RenderTest):
    def test_more_date_spellings_are_dates(self):
        for proof in ("checked 18 Dec 27", "checked Dec 18, 27",
                      "checked 2027 Dec 18", "checked 12-2027"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderMissingFiguresTest(RenderTest):
    def test_deleting_the_figures_does_not_uncheck_the_claims(self):
        result, before, after = self.render(lambda s: s.pop("sillage"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)


class RenderShapeTest(RenderTest):
    def test_unknown_fields_are_refused(self):
        for mutate in (
            lambda s: s.update(claim="12+ merged PRs"),
            lambda s: s["projects"][0].update(extra="2,098 scents"),
            lambda s: s["shopfront"][0].update(stars=50),
            lambda s: s["sillage"].update(users=9999),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderSynonymTest(RenderTest):
    def test_synonyms_and_plus_figures_must_agree(self):
        base = "2,097 scents · 587 guides · 134 verified bottle photos"
        for proof in (base + " · 2,098 fragrances",
                      base + " · 588 fragrance guides",
                      base + " · photos: 135",
                      base + " · 2,097+ scents",
                      base + " · 2.098 scents",
                      base + " · 2 098 scents"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][0].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_the_same_figure_in_another_separator_agrees(self):
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(proof="2.097 fragrances"))
        self.assertEqual(result.returncode, 0, result.stderr)

class RenderRenamedRowTest(RenderTest):
    def test_renaming_the_sillage_row_does_not_uncheck_it(self):
        for mutate in (
            lambda s: (s["projects"][0].update(
                name="Sillage app", proof="9,999 scents"), s.pop("sillage")),
            lambda s: s["projects"][0].update(
                name="Sillage app", proof="9,999 scents"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)

class RenderSeptPercentTest(RenderTest):
    def test_sept_and_percent_scores_are_claims_too(self):
        for mutate in (
            lambda s: s["projects"][1].update(proof="checked 18 Sept 2027"),
            lambda s: s["projects"][1].update(proof="checked Sept. 18, 2027"),
            lambda s: s["projects"][3].update(proof="v0.1.0 · shopfront 100%"),
            lambda s: s["projects"][3].update(proof="v0.1.0 · score: 100 percent"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderRound41MarksTest(RenderTest):
    def test_newer_invisible_marks_are_refused_on_the_board(self):
        for mark in ("\u206a", "\u206f", "\U000e0100", "\U000e01ef"):
            with self.subTest(mark=repr(mark)):
                result, before, after = self.render(
                    lambda s, mark=mark: s["projects"][0].update(
                        proof="2,097 scents" + mark + " \u00b7 587 guides \u00b7 134 verified bottle photos"))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderRound41FiguresTest(RenderTest):
    def test_capital_and_separated_figures_must_agree(self):
        for proof in ("2,098 SCENTS", "2_098 scents", "2'098 scents",
                      "2\u2009098 scents", "SCENTS: 2,098"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(proof="2_097 scents"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound41ScoreDateTest(RenderTest):
    def test_a_bare_score_and_a_hyphenated_short_date_are_claims_too(self):
        for mutate in (
            lambda s: s["projects"][3].update(proof="v0.1.0 \u00b7 shopfront: 100"),
            lambda s: s["projects"][3].update(proof="v0.1.0 \u00b7 score 100"),
            lambda s: s["projects"][1].update(proof="checked 18-12-27"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderRound42FiguresTest(RenderTest):
    def test_dashed_and_bracketed_figures_must_agree(self):
        for mutate in (
            lambda s: s["projects"][1].update(proof="scents \u2014 2,098"),
            lambda s: s["projects"][1].update(proof="scents (2,098)"),
            lambda s: s["projects"][1].update(proof="2,098 of scents"),
            lambda s: s["projects"][3].update(proof="shopfront score of 100"),
            lambda s: s["projects"][3].update(proof="scored 100"),
            lambda s: s["projects"][3].update(proof="shopfront \u2014 100"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderRound42DateTest(RenderTest):
    def test_a_dotted_short_date_is_a_claim_too(self):
        result, before, after = self.render(
            lambda s: s["projects"][1].update(proof="checked 18.12.27"))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][3].update(proof="v0.1.0 \u00b7 shopfront 99/100"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound42HostTest(RenderTest):
    def test_a_reserved_host_is_not_a_project_link(self):
        for url in ("https://foo.local/Sillage/", "https://foo.internal/Sillage/",
                    "https://foo.onion/Sillage/", "https://example.com/Sillage/",
                    "https://foo.example.org/Sillage/"):
            with self.subTest(url=url):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][0].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderRound43FiguresTest(RenderTest):
    def test_symbol_separated_and_over_figures_must_agree(self):
        for mutate in (
            lambda s: s["projects"][1].update(proof="scents / 2,098"),
            lambda s: s["projects"][1].update(proof="scents | 2,098"),
            lambda s: s["projects"][1].update(proof="scents \u2192 2,098"),
            lambda s: s["projects"][1].update(proof="scents [2,098]"),
            lambda s: s["projects"][1].update(proof="2,098 / scents"),
            lambda s: s["projects"][1].update(proof="over 2,097 scents"),
            lambda s: s["projects"][1].update(proof="more than 2,097 scents"),
            lambda s: s["projects"][3].update(proof="shopfront | 100"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderRound43DateTest(RenderTest):
    def test_a_compact_or_glued_date_is_a_claim_too(self):
        for proof in ("checked 18_12_2027", "checked 18 12 2027",
                      "checked 20271218", "checked 18Dec2027",
                      "checked Dec2027", "checked 2027 Dec",
                      "checked 2027.12", "checked 12.2027",
                      "checked 18/Dec/2027", "checked Dec/18/2027"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][3].update(proof="v0.1.0 \u00b7 shopfront 99/100"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound43HostTest(RenderTest):
    def test_a_numeric_ending_or_unbounded_link_is_not_a_project_link(self):
        for url in ("https://foo.123/Sillage/", "https://foo.x/Sillage/",
                    "https://foo.c/Sillage/",
                    "https://github.com/" + "a" * 5000):
            with self.subTest(url=url[:40]):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][0].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderRound44FiguresTest(RenderTest):
    def test_qualified_and_total_figures_must_agree(self):
        for mutate in (
            lambda s: s["projects"][1].update(proof="nearly 2,097 scents"),
            lambda s: s["projects"][1].update(proof="almost 2,097 scents"),
            lambda s: s["projects"][1].update(proof="approx 2,097 scents"),
            lambda s: s["projects"][1].update(proof="scents ~ 2,098"),
            lambda s: s["projects"][1].update(proof="2,098 total scents"),
            lambda s: s["projects"][1].update(proof="scents total 2,098"),
            lambda s: s["projects"][1].update(proof="photos of bottles: 135"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)


class RenderRound44ScoreTest(RenderTest):
    def test_a_hundred_spelled_out_is_the_same_denominator(self):
        for proof in ("100 out of a hundred", "100 out of one hundred"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderRound44HostTest(RenderTest):
    def test_a_dot_segment_is_not_a_project_link(self):
        for url in ("https://github.com/t3hj/../evil",
                    "https://github.com/%2e%2e/evil",
                    "https://github.com//t3hj"):
            with self.subTest(url=url):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][0].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)


class RenderRound45NameTest(RenderTest):
    def test_a_lookalike_letter_is_the_same_name(self):
        # Cyrillic a in Sillage, figures deleted, unchecked claims.
        def mutate(s):
            s["projects"][0].update(
                name="Sill\u0430ge",
                proof="9,999 scents \u00b7 999 guides \u00b7 999 verified bottle photos")
            s.pop("sillage")
        result, before, after = self.render(mutate)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)
        # A homoglyph duplicate is a duplicate.
        result, before, after = self.render(
            lambda s: s["projects"].append(
                dict(s["projects"][5], name="Sentin\u0435l")))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, after)


class RenderRound45FigureTest(RenderTest):
    def test_a_k_figure_and_its_synonyms_must_agree(self):
        for proof in ("2.1k scents in the catalogue",
                      "catalogue of 2,098 entries",
                      "135 bottle images",
                      "588 articles",
                      "\u00b2\u2070\u2079\u2078 scents"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        # An exact thousands spelling agrees with the figure.
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(
                proof="2.097k scents in the catalogue"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound45DateTest(RenderTest):
    def test_an_ordinal_in_a_sentence_is_still_a_date(self):
        for proof in ("checked December the 18th, 2027",
                      "checked 20th of December 2026"):
            with self.subTest(proof=proof):
                # The second is after an 18 Dec stamp in its month.
                def mutate(s, proof=proof):
                    s["projects"][1].update(proof=proof)
                    if "2026" in proof:
                        s.update(updated="2026-12-18")
                result, before, after = self.render(mutate)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)

    def test_boards_end_shortly_after_the_last_row(self):
        # The proof board kept a 410 minimum from a taller layout:
        # six rows ended at y=324 and 86px of empty board sat
        # under them in every render of the profile.
        import re
        result, _, after = self.render(lambda s: None)
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("proof-board.svg", "shopfront.svg"):
            svg = after[name]
            height = int(re.search(r'height="(\d+)"', svg).group(1))
            last_y = max(int(y) for y in re.findall(r'<text x="\d+" y="(\d+)"', svg))
            self.assertLessEqual(height - last_y, 40, name)
            self.assertGreaterEqual(height - last_y, 20, name)


class RenderRound52ScoreTest(RenderTest):
    def test_a_score_denominator_in_other_words_must_agree(self):
        # "100 of 100", "100 in 100" and the fraction slashes
        # printed beside a 99/100 row unchecked: only the slash
        # and "out of" spellings were read as scores.
        for proof in ("100 of 100", "100 in 100",
                      "100\u2044100", "100\u2215100"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][3].update(proof="99 of 100"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderScoreQualifierTest(RenderTest):
    def test_a_qualified_score_must_not_claim_more_or_less(self):
        # "over 99/100", "nearly 99/100" and "99+/100" printed
        # beside a 99/100 row unchecked: the figure agreed and
        # the qualifier quietly claimed a different score, the
        # same fault the Sillage figures are already refused for.
        # A fullwidth denominator ("99/１００") was not read as a
        # score at all, and a bare percent in a scored project's
        # proof ("linted 100%") quoted the score in other units.
        for proof in ("shopfront over 99/100", "shopfront nearly 99/100",
                      "shopfront 99+/100", "shopfront 99/100+",
                      "shopfront ~99/100", "shopfront approx. 99/100",
                      "shopfront 100/１００", "linted 100%",
                      "linted 100 percent"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("shopfront 99/100", "linted 99%"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)


class RenderBrandsFigureTest(RenderTest):
    def test_a_brands_figure_in_the_sillage_row_must_agree(self):
        # Brands is carried in status.json but not rendered, so
        # no check ever read it: "999 brands" in the Sillage
        # proof printed beside the carried figure unchecked, a
        # claim in the single source waiting to be quoted. The
        # check only enforces agreement with the carried figure;
        # whether that figure itself is right stays Tehj's call.
        status = json.loads((ROOT / "status.json").read_text())
        brands = status["sillage"]["brands"]
        base = status["projects"][0]["proof"]
        for proof in (f"{base} · 999 brands",
                      f"{base} · brands: 999",
                      f"{base} · over {brands} brands",
                      f"{base} · {brands}+ brands"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][0].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][0].update(
                proof=f"{base} · {brands} brands"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound54ScoreTest(RenderTest):
    def test_a_score_qualifier_in_symbols_or_other_words_must_agree(self):
        # ">99/100", "at least 99/100", "up to 99/100" and
        # "99/100 or better" printed beside a 99/100 row: the
        # figure agreed and the words around it claimed more or
        # less, the fault the word qualifiers were refused for.
        # "100 per cent" spelled the percent in two words past
        # the percent check, and a bare "100 points" in a scored
        # project's proof quoted the score in other units again.
        for proof in ("shopfront >99/100", "shopfront \u226599/100",
                      "at least 99/100", "minimum 99/100",
                      "up to 99/100", "99/100 or better",
                      "99/100 or more", "linted 100 per cent",
                      "100 points", "100 pts",
                      "100 points out of 100"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("shopfront 99/100", "linted 99 per cent",
                      "99 points", "99 points out of 100"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)
        # An unscored project's points are its own claim.
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(proof="100 points"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound54DateTest(RenderTest):
    def test_a_month_year_with_a_separator_is_still_a_date(self):
        # "checked Dec-2027", "checked 2027/Dec", "checked
        # Dec_2027" and the glued comma in "18 Dec,2027" printed
        # a future check beside a 2026 stamp: only the spaced
        # month-year and comma-space spellings were read.
        for proof in ("checked Dec-2027", "checked 2027-Dec",
                      "checked Dec/2027", "checked 2027/Dec",
                      "checked Dec.2027", "checked 2027.Dec",
                      "checked Dec_2027", "checked 2027_Dec",
                      "checked 18 Dec,2027", "checked Dec 18,2027"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("checked Dec-2026", "checked 18 Dec,2026"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound55ScoreTest(RenderTest):
    def test_a_score_spelled_out_or_in_other_units_must_agree(self):
        # "one hundred percent", "a hundred points", "100 per-cent",
        # "100 pct" and "99-out-of-100" printed beside a 99/100 row:
        # the figure was right or wrong in words and units the
        # checks never read.
        for proof in ("shopfront 99/100, linted 100 per-cent",
                      "shopfront 99/100, linted 100 pct",
                      "one hundred percent", "a hundred points",
                      "one hundred out of a hundred",
                      "score: one hundred", "100-out-of-100"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("ninety-nine out of a hundred",
                      "ninety nine percent", "99 per-cent",
                      "99-out-of-100"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)
        # An unscored project's spelled-out percent is its own.
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(
                proof="one hundred percent deterministic"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound55DateTest(RenderTest):
    def test_a_month_name_joined_by_dots_or_underscores_is_a_date(self):
        # "checked Dec.18.2027", "checked 18_Dec_2027" and the
        # glued "checked 2027Dec18" printed a future check beside
        # a 2026 stamp: only the spaced, slashed and hyphenated
        # month-name forms were read at day precision.
        for proof in ("checked Dec.18.2027", "checked 18_Dec_2027",
                      "checked Dec_18_2027", "checked 2027.Dec.18",
                      "checked 2027_Dec_18", "checked 2027Dec18",
                      "checked 18Dec27"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("checked Dec.18.2026", "checked 18_Dec_2026"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound56ScoreTest(RenderTest):
    def test_a_hyphenated_or_bare_hundred_score_must_agree(self):
        # "100-percent", "one-hundred-percent" and a bare
        # "hundred percent" printed beside a 99/100 row: the
        # percent checks wanted a space before the unit and an
        # article before the hundred, and both spellings walked
        # past them.
        for proof in ("100-percent", "100-per-cent",
                      "one-hundred-percent", "hundred percent",
                      "hundred points", "score: hundred"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("99-percent", "ninety-nine-percent"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][3].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)
        # An unscored project's hyphenated percent is its own.
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(
                proof="100-percent deterministic"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound56DateTest(RenderTest):
    def test_a_bare_future_year_after_checked_is_a_date(self):
        # A bare future year printed a future check beside the
        # stamp: every month-and-year spelling was read and
        # the year on its own was not. A comma after the day in
        # "Dec.18,2027" and an apostrophe year glued to the month
        # ("18Dec'27", "Dec 18 '27") slipped past the same way.
        # The future year is worked out, not written down: the
        # written-down one stopped being future on 1 Jan 2027
        # and five of these checks failed on the year turning.
        future = datetime.date.today().year + 1
        for proof in (f"last checked {future}", f"checked in {future}",
                      f"verified {future}", "checked Dec.18,2027",
                      "checked 18Dec'27", "checked Dec 18 '27"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("last checked 2026", "checked in 2026",
                      "checked Dec.18,2026"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)


class RenderRound56UrlTest(RenderTest):
    def test_a_link_with_unencoded_symbols_is_not_plain(self):
        # A backslash is a slash to a browser and the pipe, caret,
        # backtick, braces, angle brackets, quote and square
        # brackets are percent-encoded on the way out: each sat in
        # the single source as the project link while pointing
        # somewhere other than the text shows.
        for url in ("https://github.com/t3hj\\evil",
                    "https://github.com/t3hj|evil",
                    "https://github.com/t3hj^evil",
                    "https://github.com/t3hj`evil",
                    "https://github.com/t3hj{evil}",
                    "https://github.com/t3hj<evil>",
                    'https://github.com/t3hj"evil',
                    "https://github.com/t3hj[evil]"):
            with self.subTest(url=url):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][3].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][3].update(
                url="https://github.com/t3hj/agent-receipts"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderRelativeDateTest(RenderTest):
    def test_a_relative_or_quarter_date_is_still_a_date(self):
        # Every absolute spelling was read, but "checked
        # tomorrow", "checked next week" and "checked Q1 2027"
        # printed a check that had not happened beside a 2026
        # stamp. A relative day is unprovable from the file
        # whenever it renders, so it is refused outright; a
        # quarter, season or part of a year stands at its first
        # month, like the month-year forms.
        for proof in ("checked tomorrow", "checked next week",
                      "checked next month", "checked next year",
                      "verified in a week", "as of next Friday",
                      "last checked today", "checked yesterday",
                      f"checked Q1 {datetime.date.today().year + 1}",
                      f"checked early {datetime.date.today().year + 1}",
                      "checked spring 2027", "checked winter 2027"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        for proof in ("checked Q4 2026", "checked late 2026",
                      "checked autumn 2026", "checked 18 Dec 2026"):
            with self.subTest(proof=proof):
                result, _, _ = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertEqual(result.returncode, 0, result.stderr)


class RenderRelativePastDateTest(RenderTest):
    def test_a_relative_past_date_is_still_a_date(self):
        # "checked tomorrow" and "checked next week" were
        # refused, but the past spellings printed the same
        # unprovable claim: "checked last week", "checked
        # this month", "checked recently" and "checked a
        # week ago" are dated by the reader's calendar, not
        # the board's stamp, and go stale without changing.
        for proof in ("checked last week", "checked last month",
                      "checked last year", "verified last Friday",
                      "checked this week", "checked this month",
                      "as of this year", "checked recently",
                      "checked a week ago", "checked 3 days ago",
                      "last checked a month ago"):
            with self.subTest(proof=proof):
                result, before, after = self.render(
                    lambda s, proof=proof: s["projects"][1].update(
                        proof=proof))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][1].update(
                proof="last checked 18 Dec 2026"))
        self.assertEqual(result.returncode, 0, result.stderr)


class CredentialPathTest(RenderTest):
    def test_a_credential_segment_in_a_project_url_is_refused(self):
        # Query and fragment tokens were refused, but the same
        # credential as a path segment — a token, cookie or CVV
        # with its value after it — sat in the single source
        # waiting to be copied as the project link. A plain
        # segment that merely contains the word still renders.
        for url in ("https://github.com/t3hj/token/abc123",
                    "https://github.com/t3hj/cookie/abc123",
                    "https://github.com/t3hj/session-cookie/abc123",
                    "https://github.com/t3hj/cvv/123",
                    "https://github.com/t3hj/order/123456",
                    "https://github.com/t3hj/token_abc123",
                    "https://github.com/t3hj;token=abc123"):
            with self.subTest(url=url):
                result, before, after = self.render(
                    lambda s, url=url: s["projects"][0].update(url=url))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(before, after)
        result, _, _ = self.render(
            lambda s: s["projects"][0].update(
                url="https://github.com/t3hj/cookie-jar"))
        self.assertEqual(result.returncode, 0, result.stderr)


class RenderPagesFigureTest(RenderTest):
    def test_the_page_count_must_agree_like_the_guide_count(self):
        # Guides had a structured figure to agree with and pages
        # did not: "560 guides on 999 pages" rendered onto the
        # board unchecked, and deleting a pages figure would
        # have unchecked it again.
        status = json.loads((ROOT / "status.json").read_text())
        base = status["projects"][0]["proof"]
        pages = status["sillage"]["pages"]
        for mutate in (
            lambda s: s["projects"][0].update(
                proof=base.replace(f"{pages} pages", "999 pages")),
            lambda s: s["projects"][0].update(
                proof=f"{base} · 999 pages"),
            lambda s: s["projects"][0].update(
                proof=f"{base} · pages: 999"),
            lambda s: s["sillage"].pop("pages"),
            lambda s: s["sillage"].update(pages="599"),
        ):
            result, before, after = self.render(mutate)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(before, after)
        result, _, after = self.render(lambda s: None)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"{pages} pages", after["proof-board.svg"])
