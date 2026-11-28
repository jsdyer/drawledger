import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build import ROOT, build
from refresh import parse


class DataTests(unittest.TestCase):
    def test_split_rounds_and_guard(self):
        entry = dict(drawNumber="91a", drawNumberURL="<a href='/en/immigration-refugees-citizenship/instructions.html'>91a</a>",
                     drawDate="2018-05-30", drawName="Test group", drawCRS="500", drawSize="1,000", drawCutOff="")
        result = parse([entry, dict(entry, drawNumber="91b")])
        self.assertEqual([r["number"] for r in result], ["91b", "91a"])
        self.assertEqual(result[0]["invitations"], 1000)
        for rows, old in [([entry, entry], ()), ([entry], ["91b"]), ([dict(entry, drawCRS="-1")], ())]:
            with self.assertRaises(ValueError):
                parse(rows, old)

    def test_sitemap_and_source_selection(self):
        build()
        dist = ROOT / "dist"
        rows = json.loads((dist / "data/rounds.json").read_text())
        groups = {r["group"] for r in rows}
        locs = [node.text for node in ET.parse(dist / "sitemap.xml").findall(".//{*}loc")]
        self.assertEqual(len(set(locs)), len(rows) + len(groups) + 1)
        for url in locs:
            path = url.removeprefix("https://coolcode.ca/drawledger/")
            self.assertTrue((dist / path / "index.html").exists())
        page = (dist / "rounds/91a/index.html").read_text()
        self.assertIn('href="../../?round=91a#history"', page)
        self.assertIn("www.canada.ca/en/immigration-refugees-citizenship/", page)
        self.assertIn('rel="canonical"', page)
        self.assertIn('data-tool-id="drawledger"', (dist / "index.html").read_text())
