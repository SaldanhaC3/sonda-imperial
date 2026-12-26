import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from fb_ads_scraper.parser import extract_ads_from_payload, parse_ad
from fb_ads_scraper.scoring import force_score

RAW = {
    "ad_archive_id": "123",
    "page_id": "9",
    "page_name": "Loja X",
    "start_date": 1700000000,
    "is_active": True,
    "collation_count": 4,
    "publisher_platform": ["FACEBOOK", "INSTAGRAM"],
    "snapshot": {"body": {"text": "Compre agora"}, "cta_text": "Saiba mais",
                 "images": [{"original_image_url": "http://img/a.jpg"}]},
}


class ParserTest(unittest.TestCase):
    def test_extract_nested(self):
        payload = {"data": {"x": [{"edges": [{"node": {"collated_results": [RAW]}}]}]}}
        self.assertEqual([a["ad_archive_id"] for a in extract_ads_from_payload(payload)], ["123"])

    def test_parse_fields(self):
        ad = parse_ad(RAW)
        self.assertEqual(ad["ad_body"], "Compre agora")
        self.assertEqual(ad["page_name"], "Loja X")
        self.assertEqual(ad["start_date"], "2023-11-14")
        self.assertIsNotNone(ad["force_score"])


class ScoringTest(unittest.TestCase):
    def test_saturated_is_100(self):
        ad = {"start_date": "2024-01-01", "is_active": True, "collation_count": 10,
              "publisher_platform": ["a", "b", "c", "d"]}
        self.assertEqual(force_score(ad, date(2025, 1, 1))["force_score"], 100)

    def test_inactive_penalty_and_tier(self):
        ad = {"start_date": "2024-01-01", "end_date": "2024-06-29", "is_active": False,
              "collation_count": 10, "publisher_platform": ["a", "b", "c", "d"]}
        r = force_score(ad, date(2025, 1, 1))
        self.assertEqual((r["force_score"], r["force_tier"], r["days_running"]), (70, "lendario", 180))

    def test_no_date(self):
        self.assertIsNone(force_score({})["force_score"])


class ServerTest(unittest.TestCase):
    def test_variation_groups(self):
        from app.server import _variation_groups
        ads = [{"ad_archive_id": i, "page_id": "1", "ad_body": b} for i, b in
               [(1, "Oi, mundo!"), (2, "oi mundo"), (3, "outro")]]
        self.assertEqual(_variation_groups(ads), {"1": ("A", 2), "2": ("A", 2)})

    def test_diff_with_previous_collection(self):
        import app.server as srv
        with tempfile.TemporaryDirectory() as d:
            srv.OUTPUT_DIR = Path(d)
            old = Path(d) / "fb_ads_botox_20260101-100000.json"
            old.write_text(json.dumps([{"ad_archive_id": "1"}, {"ad_archive_id": "2"}]))
            (Path(d) / "fb_ads_botox-sp_20260101-110000.json").write_text("[]")  # outra busca
            prev = srv._previous_file("fb_ads_botox_20260102-100000.json")
            self.assertEqual(prev, old)
            diff, new = srv._diff([{"ad_archive_id": "2"}, {"ad_archive_id": "3"}], prev)
            self.assertEqual((diff["new"], diff["gone"], new), (1, 1, {"3"}))
            self.assertIsNone(srv._diff([{"ad_archive_id": "2"}], prev)[0]["gone"])
            self.assertIsNone(srv._previous_file("fb_ads_botox_20260101-100000.json"))


class OpenPathTest(unittest.TestCase):
    def test_opens_outside_windows(self):
        import app.server as srv
        for platform, cmd in (("darwin", "open"), ("linux", "xdg-open")):
            with mock.patch.object(srv.sys, "platform", platform), \
                    mock.patch.object(srv.subprocess, "Popen") as popen:
                srv._open_path("x.html")
            popen.assert_called_once_with([cmd, "x.html"])


class ReportTest(unittest.TestCase):
    def test_report_escapes_and_counts(self):
        from fb_ads_scraper.report import build_report
        ads = [parse_ad(RAW), parse_ad(dict(RAW, ad_archive_id="124", page_name="<script>"))]
        html = build_report(ads, "botox", {"new": 2, "gone": None})
        self.assertIn("<b>2</b>anúncios", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("saíram", html)

    def test_brief_merges_copies_and_keeps_textless_apart(self):
        from fb_ads_scraper.report import build_brief
        blank = dict(RAW, snapshot={})
        ads = [parse_ad(RAW), parse_ad(dict(RAW, ad_archive_id="124")),
               parse_ad(dict(blank, ad_archive_id="125")), parse_ad(dict(blank, ad_archive_id="126"))]
        md = build_brief(ads, "botox")
        self.assertIn("4 anúncios, 3 criativos distintos", md)
        self.assertIn("copias_na_amostra 2", md)

    def test_brief_leaves_catalog_templates_out_of_the_list(self):
        from fb_ads_scraper.report import build_brief
        ad = parse_ad(RAW)
        md = build_brief([
            dict(ad, ad_archive_id="201", ad_title="{{product.name}} - {{product.price}}", ad_body="{{product.brand}}"),
            dict(ad, ad_archive_id="202", ad_title="{{product.name}}", ad_body="Frete grátis hoje"),
        ], "botox")
        self.assertIn("2 anúncios", md)
        self.assertIn("fora da lista abaixo: 1", md)
        self.assertNotIn("id 201", md)
        self.assertIn("Frete grátis hoje", md)
        self.assertNotIn("{{", md)


if __name__ == "__main__":
    unittest.main()
